"""Builds the Ritz Affair database, chapters.json, schema.svg and solution.sql. Stdlib only."""
import argparse
import base64
import datetime
import functools
import hashlib
import hmac
import json
import os
import random
import re
import sqlite3
import unicodedata

import bakery
import erd

import plot
from plot import STOP_WORDS

SEASONS = 5   # compete databases the deploy builds (site/season-1..5.*); a season record picks one


def normalise(s):
    """Same rules as normalise() in site/shared.js. Keep both in sync (fixture in chapters.json).
    Lowercase word/digit tokens; a lone letter glues to the digits after it (A-7, A 7, A7 -> a7) before stop words
    go (accents fold first: NFKD, marks dropped, oe/ae ligatures spelled out); a trailing STOP (telegram punctuation) goes when other tokens remain; all-digit answers drop leading zeros."""
    s = re.sub(r"\bn(?:\s*\.?\s*[\u00b0\u00ba]|\.o\b)", " ", s.lower(), flags=re.A)   # "n\u00b0 12", "n.\u00ba 12": the n is "number"
    s = unicodedata.normalize("NFKD", s.replace("\u0153", "oe").replace("\u00e6", "ae"))
    s = "".join(c for c in s if not unicodedata.category(c).startswith("M"))   # accents fold: "Opera" = "Op\u00e9ra"
    tokens = []
    for t in re.findall(r"[a-z0-9]+", s):
        if tokens and len(tokens[-1]) == 1 and tokens[-1].isalpha() and t.isdigit():
            tokens[-1] += t
        else:
            tokens.append(t)
    tokens = [t for t in tokens if t not in STOP_WORDS]
    if len(tokens) > 1 and tokens[-1] == "stop":
        tokens.pop()
    if tokens and all(t.isdigit() for t in tokens):
        return "".join(tokens).lstrip("0") or "0"
    return " ".join(tokens)


DDL = """
CREATE TABLE address (
  id INTEGER PRIMARY KEY, number INTEGER, street TEXT, arrondissement INTEGER);
CREATE TABLE person (
  id INTEGER PRIMARY KEY, name TEXT, nationality TEXT, born_year INTEGER, occupation TEXT,
  address_id INTEGER REFERENCES address(id));
CREATE TABLE police_report (
  id INTEGER PRIMARY KEY, date INTEGER, city TEXT, place TEXT, type TEXT, description TEXT);
CREATE TABLE suite (
  id INTEGER PRIMARY KEY, floor INTEGER, view TEXT);
CREATE TABLE hotel_register (
  id INTEGER PRIMARY KEY, guest_name TEXT, suite INTEGER REFERENCES suite(id), floor INTEGER, price INTEGER,
  checkin INTEGER, checkout INTEGER);
CREATE TABLE interview (
  id INTEGER PRIMARY KEY, person_name TEXT, date INTEGER, transcript TEXT);
CREATE TABLE cab_ride (
  id INTEGER PRIMARY KEY, plate TEXT, date INTEGER, time INTEGER, pickup TEXT, dropoff TEXT,
  fare INTEGER, currency TEXT);
CREATE TABLE bank_account (
  id INTEGER PRIMARY KEY, person_id INTEGER REFERENCES person(id), bank TEXT);
CREATE TABLE bank_transaction (
  id INTEGER PRIMARY KEY, account_id INTEGER REFERENCES bank_account(id),
  counterparty_id INTEGER REFERENCES bank_account(id), date INTEGER, amount INTEGER, type TEXT);
CREATE TABLE telegram (
  id INTEGER PRIMARY KEY, office TEXT, date INTEGER, time INTEGER, sender TEXT, recipient TEXT,
  suite INTEGER REFERENCES suite(id), text TEXT);
CREATE TABLE room_service (
  id INTEGER PRIMARY KEY, suite INTEGER REFERENCES suite(id), date INTEGER, time INTEGER, item TEXT, amount INTEGER);
CREATE TABLE train_ticket (
  id INTEGER PRIMARY KEY, person_id INTEGER REFERENCES person(id), date INTEGER, train TEXT,
  destination TEXT);
CREATE TABLE luggage (
  id INTEGER PRIMARY KEY, ticket_id INTEGER REFERENCES train_ticket(id), trunk_no TEXT,
  owner_name TEXT, weight_kg INTEGER);
CREATE TABLE lift_log (
  id INTEGER PRIMARY KEY, date INTEGER, time INTEGER, floor INTEGER, suite INTEGER REFERENCES suite(id), direction TEXT);
"""


def ilike(pattern, value, escape=None):
    """Case-insensitive LIKE, as site/strict.js ilike(): the terminal runs ILIKE as REGEXP bound to it."""
    if pattern is None or value is None:
        return None
    out, chars = [], iter(str(pattern))
    for ch in chars:
        out.append(re.escape(next(chars, "")) if escape is not None and ch == str(escape)
                   else ".*" if ch == "%" else "." if ch == "_" else re.escape(ch))
    return int(re.fullmatch("".join(out), str(value), re.I | re.S) is not None)


PG_TOKEN = re.compile(r"""(\s+|--[^\n]*|/\*[\s\S]*?(?:\*/|$))|('(?:[^']|'')*')|("(?:[^"]|"")*")|(`[^`]*`|\[[^\]]*\])|"""
                       r"""((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|([^\W\d][\w$]*)|(<=|>=|<>|!=|==|\|\||::|[-+*/%(),.;=<>|&~?:@^!])|([\s\S])""")
TOKEN_KINDS = (None, "str", "qid", "bq", "num", "word", "op", "bad")
# site/strict.js RESERVED, SQLITE_TYPE
RESERVED = set(("select from where group by having order limit offset union intersect except join inner left right full outer "
                "cross natural on using as and or not in is null like ilike glob regexp match between case when then else end with recursive "
                "distinct all exists cast over partition window asc desc values collate escape true false filter isnull notnull").split())
SQLITE_TYPE = dict([(t, "INTEGER") for t in "int integer int2 int4 int8 smallint bigint".split()]
                   + [(t, "REAL") for t in ("real", "float", "float4", "float8", "double precision")]
                   + [("numeric", "NUMERIC"), ("decimal", "NUMERIC")]
                   + [(t, "TEXT") for t in ("text", "varchar", "char", "character", "character varying", "date", "time", "timestamp")])


def sql_tokens(sql):
    """site/strict.js sqlTokens: (kind, text, lower text, start, end), whitespace and comments dropped."""
    out = []
    for m in PG_TOKEN.finditer(sql):
        if m.group(1):
            continue
        kind = TOKEN_KINDS[m.lastindex - 1]
        out.append((kind, m.group(0), m.group(0).lower() if kind == "word" else m.group(0), m.start(), m.end()))
    return out


def _match_paren(toks, k, step):
    d = 0
    while 0 <= k < len(toks):
        d += step if toks[k][1] == "(" else -step if toks[k][1] == ")" else 0
        if d == 0:
            return k
        k += step
    return -1


def _cast_type(toks, i):
    if i >= len(toks) or toks[i][0] != "word":
        return None, i
    name, i = toks[i][2], i + 1
    if i < len(toks) and (name, toks[i][2]) in (("double", "precision"), ("character", "varying")):
        name, i = name + " " + toks[i][2], i + 1
    if i < len(toks) and toks[i][1] == "(":
        while i < len(toks) and toks[i][1] != ")":
            i += 1
        if i >= len(toks):
            return None, i
        i += 1
    return name, i


def _rewrite_one(sql, toks):
    """site/strict.js rewriteOne: the leftmost x::type, LEFT(x, n) or RIGHT(x, n) rewritten, or None."""
    at = lambda k: toks[k] if 0 <= k < len(toks) else (None, "", "", 0, 0)
    for i, x in enumerate(toks):
        if x[1] == "::":
            s = i - 1
            if s < 0:
                continue
            if toks[s][1] == ")":
                while True:
                    s = _match_paren(toks, s, -1)
                    if s < 0:
                        break
                    w = at(s - 1)
                    if w[0] != "word":
                        break
                    if w[2] in ("over", "filter") and at(s - 2)[1] == ")":
                        s -= 2
                        continue
                    if w[2] not in RESERVED or w[2] in ("cast", "left", "right", "exists"):
                        s -= 1
                    break
                if s < 0:
                    continue
            elif toks[s][0] not in ("word", "qid", "str", "num"):
                continue
            elif at(s - 1)[1] == "." and at(s - 2)[0] in ("word", "qid"):
                s -= 2
            name, end = _cast_type(toks, i + 1)
            if not name:
                continue
            return (sql[:toks[s][3]] + "CAST(" + sql[toks[s][3]:toks[i - 1][4]] + " AS " + SQLITE_TYPE.get(name, name.upper()) + ")"
                    + sql[toks[end - 1][4]:])
        if x[0] == "word" and x[2] in ("left", "right") and at(i + 1)[1] == "(" and at(i - 1)[1] != ".":
            c = _match_paren(toks, i + 1, 1)
            commas, d = [], 0
            for k in range(i + 2, c):
                v = toks[k][1]
                d += 1 if v == "(" else -1 if v == ")" else 0
                if v == "," and d == 0:
                    commas.append(k)
            if c < 0 or len(commas) != 1:
                continue
            a = sql[toks[i + 2][3]:toks[commas[0] - 1][4]]
            n = sql[toks[commas[0] + 1][3]:toks[c - 1][4]]
            body = "substr(%s, 1, %s)" % (a, n) if x[2] == "left" else "substr(%s, -(%s), %s)" % (a, n, n)
            return sql[:x[3]] + body + sql[toks[c][4]:]
    return None


def sqlite_sql(sql):
    """site/strict.js toSqlite: LEFT/RIGHT become substr, x::type becomes CAST, ILIKE becomes REGEXP (strings untouched)."""
    while True:
        r = _rewrite_one(sql, sql_tokens(sql))
        if r is None:
            break
        sql = r
    out, last = "", 0
    for t in sql_tokens(sql):
        if t[0] == "word" and t[2] == "ilike":
            out, last = out + sql[last:t[3]] + "REGEXP", t[4]
    return out + sql[last:]


def strict_conn(conn):
    """The terminal's semantics (PostgreSQL's): LIKE is case-sensitive, ILIKE is not."""
    conn.execute("PRAGMA case_sensitive_like = ON")
    conn.create_function("regexp", 2, ilike)
    conn.create_function("regexp", 3, ilike)
    return conn


def empty_db():
    conn = strict_conn(sqlite3.connect(":memory:"))
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(DDL)
    return conn


STREETS = ["rue des Martyrs", "rue de Rivoli", "boulevard Haussmann", "rue Saint-Honore",
           "rue de la Paix", "avenue Montaigne", "rue Cambon", "boulevard des Capucines",
           "rue Royale", "rue du Faubourg Saint-Honore", "rue Lafayette", "rue de Clichy",
           "rue Blanche", "rue Pigalle", "boulevard de Clichy", "rue de Douai"]


_SUITE8 = {}   # season -> compete ch8's suite, read by the next seasons' draws


def plant_values(seed):
    """Every value the plot plants. Seed 1912 pins the spec's literal values; any other seed re-draws them."""
    r = random.Random(seed)
    learn = seed == 1912
    theft = 19120518
    V = dict(
        seed=seed, theft_date=theft, eve_date=19120517,
        lupin_alias="Rupert Blakeney", double_alias="Mr. Grey",
        neighbour="Lord Ashcombe", fence="Ernest Grimaud",
        comtesse="Comtesse de Cagliostro", porter="Marcel Duroc",
        report_id=2127 if learn else r.randint(1000, 2999),   # every pinned id sits inside its table's noise range
        neighbour_suite=212 if learn else r.choice([202, 204, 206, 208, 210, 212]),
        lupin_suite=214 if learn else r.choice([216, 218, 220, 222, 224]),
        ortega_suite=218 if learn else 0,  # set below, must differ from lupin_suite
        plate="75-2041" if learn else "75-2%03d" % r.randint(100, 999),
        fence_number=27 if learn else r.randint(3, 60),
        fence_street="rue des Martyrs" if learn else r.choice(STREETS),
        fence_account=2170 if learn else r.randint(1000, 3999),
        shell_account=3213 if learn else r.randint(1000, 3999),
        night_telegram_id=2718 if learn else r.randint(1500, 2900),
        trunk_no="A-7" if learn else "%s-%d" % (r.choice("ABCD"), r.randint(2, 9)),
        champagne="Clicquot 1904",
        chain_amount=40000,
        part2_code="STOP READING THE NOISE",  # typed by the student to unlock Part II
        compete_report_id=1200 if learn else r.randint(1000, 2999),
        compete_plate="75-9777" if learn else "75-9%03d" % r.randint(100, 999),
        compete_fence_number=45 if learn else r.randint(3, 60),
        compete_fence_street="rue de Clichy" if learn else r.choice(STREETS),
        compete_fence_name="Isidore Vasseur" if learn else r.choice(plot.COMPETE_FENCE_NAMES),
        compete_fence_account=1540 if learn else r.randint(1000, 3999),
        compete_shell_account=2740 if learn else r.randint(1000, 3999),
        compete_telegram_id=1800 if learn else r.randint(1500, 2900),
    )
    while V["ortega_suite"] in (0, V["lupin_suite"], V["neighbour_suite"]):
        V["ortega_suite"] = r.choice([202, 204, 206, 208, 210, 212, 216, 218, 220, 222, 224])
    while V["compete_telegram_id"] == V["night_telegram_id"]:
        V["compete_telegram_id"] = r.randint(1500, 2900)
    while V["compete_report_id"] == V["report_id"]:
        V["compete_report_id"] = r.randint(1000, 2999)
    V["accounts"] = [V[k] for k in ("fence_account", "shell_account", "compete_fence_account", "compete_shell_account")]
    while len(set(V["accounts"])) < 4:
        V["accounts"] = [r.randint(1000, 3999) for _ in range(4)]
        V["fence_account"], V["shell_account"], V["compete_fence_account"], V["compete_shell_account"] = V["accounts"]
    # compete ch8: the broker's suite and its three decoy suites share out the four floor-2 suites with no cast stay
    # (plant_part1's others[3, 5, 6, 7]), and his three orders before dawn move, per season (review R2-18); learn's
    # database keeps the first draw, so its chapters VIII and XI see the same rows.
    pool = [[s for s in FLOOR2 if s not in (V["neighbour_suite"], V["lupin_suite"], V["ortega_suite"])][i] for i in (6, 3, 5, 7)]
    times = (120, 240, 430)
    if not learn:   # his suite differs from the seasons just before (a class that played last week's cannot type it)
        r8 = random.Random(seed * 53 + 8)   # its own stream: every other value keeps its draw
        r8.shuffle(pool)
        upto = seed if seed <= 20 else 1   # seasons 1-20 only (the deploy builds 1-5): a test's random big seed looks back at none
        for k in range(1, upto):   # in order, so each earlier season finds its own predecessors already drawn
            if k not in _SUITE8:
                plant_values(k)
        last = {_SUITE8[k]: k for k in range(max(1, seed - 4), upto)}
        pool.sort(key=lambda s: last.get(s, 0))   # stable: the shuffled order, the suite used longest ago first
        times = tuple(h * 100 + r8.randint(*m) for h, m in ((1, (10, 40)), (2, (20, 59)), (4, (0, 40))))
    V["compete_suite8"], V["compete_suites8"], V["compete_times8"] = pool[0], pool, times   # his, latest, earliest, busy
    _SUITE8[seed] = pool[0]
    while (V["compete_fence_number"], V["compete_fence_street"]) == (V["fence_number"], V["fence_street"]):
        V["compete_fence_number"] = r.randint(3, 60)
        V["compete_fence_street"] = r.choice(STREETS)
    V["fence_address"] = "%d %s" % (V["fence_number"], V["fence_street"])
    V["plate_prefix"] = V["plate"][:4]          # "75-2"
    V["compete_plate_prefix"] = V["compete_plate"][:4]
    V["compete_fence_address"] = "%d %s" % (V["compete_fence_number"], V["compete_fence_street"])
    V["chain"] = []                              # filled by plant_part2: [(account_id, amount), ...]
    V["chain_last"] = V["chain_amount"]          # the last hop's amount: 2 per cent off, seven times (ch XII's traps)
    for _ in range(7):
        V["chain_last"] = round(V["chain_last"] * 0.98)
    if not learn:   # one fence per season (the draw above stays, so later values do not move)
        names = plot.COMPETE_FENCE_NAMES
        V["compete_fence_name"] = names[1 + (seed - 1) % (len(names) - 1)]
    # compete structural variants (owner, 2026-10-10), drawn after every older value so those stay as they were
    V["compete_night"] = 19120611                # ch1: the night manager's night, a day either side
    V["compete_night_lo"], V["compete_night_hi"] = _add_days(V["compete_night"], -1), _add_days(V["compete_night"], 1)
    side = 1 if learn else r.choice([-1, 1])
    V["compete_report_date"] = _add_days(V["compete_night"], side)          # the burglary, at one edge of the window
    V["compete_quiet_day"] = _add_days(V["compete_night"], -side)           # the other edge: no Meurice report at all
    V["compete_window_burglary_date"] = _add_days(V["compete_night"], 2 * side)   # the ground-floor decoy, a day outside
    V["compete_suite2"] = 317 if learn else r.randint(303, 340)            # ch2: third floor, just below the royal pair
    V["compete_suite2_price"] = 205 if learn else r.randint(160, 230)
    V["lagarde_figure"] = V["compete_plate"][-2]                           # ch3: the figure before the last
    V["compete_plate_pattern"] = V["compete_plate_prefix"] + "_" + V["lagarde_figure"] + "_"   # "75-9_7_"
    return V


# Census names mix the archive's references ("Luigi Baggins"); planted surnames (Grimaud, Duroc, the cast,
# plot.COMPETE_FENCE_NAMES) are never in LAST, so a person.name filter on one stays unambiguous.
FIRST = ["Vito", "Rhett", "Dorothy", "Travis", "Forrest", "Bilbo", "Frodo", "Samwise", "Ilsa", "Rick", "Norman",
         "Marty", "Emmett", "Sarah", "Kyle", "Leia", "Han", "Luke", "Jon", "Arya", "Eddard", "Mario", "Luigi",
         "Peach", "Zelda", "Link", "Gordon", "Lara", "Leeroy", "Perceval", "Karadoc", "Arthur", "Lancelot",
         "Bohort", "Gauvain", "Yvain", "Guenievre", "Seli", "Leodagan", "Phileas", "Gustave", "Gabrielle",
         "Pablo", "Gaston", "Camille", "Auguste", "Edmond", "Cosette", "Cyrano", "Keyser", "Quint", "Oscar"]
LAST = ["Kane", "Corleone", "Dawson", "Brody", "Gale", "Diggs", "Anderson", "Butler", "Bickle", "Montana",
        "Gump", "Baggins", "Gamgee", "Blaine", "Lund", "Bates", "Bond", "McFly", "Sear", "Connor", "Reese",
        "Solo", "Organa", "Kenobi", "Skywalker", "Stark", "Snow", "Soze", "Chaplin", "Toadstool", "Freeman",
        "Robotnik", "Masters", "McCloud", "Croft", "Jenkins", "Pajitnov", "Pendragon", "du Lac", "de Galles",
        "de Vannes", "de Gaunes", "Proust", "Fogg", "Eiffel", "Curie", "Chanel", "Picasso", "Magritte",
        "Houdini", "Leroux", "Flammarion", "Lumiere", "Melies", "Bernhardt", "Monet", "Valjean", "Javert",
        "Dantes", "de Bergerac", "Mustard", "Peacock", "Plum"]
NATION = ["French"] * 8 + ["English", "German", "Italian", "Spanish", "American", "Argentine"]
OCCUP = ["clerk", "seamstress", "cab driver", "waiter", "banker", "jeweller", "actress", "student",
         "engineer", "lawyer", "shopkeeper", "concierge", "journalist", "painter", "gentleman", None]
PLACES = ["Place Vendome", "Gare du Nord", "Gare Saint-Lazare", "Opera", "Place de la Concorde",
          "Les Halles", "Montmartre", "Jardin des Tuileries", "Pont Neuf", "Place de la Bastille",
          "Bois de Boulogne", "Champs-Elysees", "Boulevard Saint-Germain", "Gare de Lyon"]
ITEMS = [("coffee", 2), ("tea", 2), ("croissants", 3), ("omelette", 5), ("consomme", 6),
         ("sole meuniere", 14), ("Clicquot 1904", 40), ("Pommery 1906", 35), ("cognac", 8),
         ("oysters", 18), ("chateaubriand", 22), ("ice", 1)]
TYPES = ["theft", "burglary", "assault", "fraud", "lost property", "disturbance", "vandalism"]
# Hotel guests reuse the noise's references (films, games, Kaamelott, the Belle Epoque, Cluedo) in 1912 dress.
# Keep it noise: no cast name, no apostrophe (students type these), no FILM_LINES fragment.
GUESTS = [
    # films
    "Mr. C. F. Kane", "Don Vito Corleone", "Mr. Michael Corleone", "Mlle Cendrillon", "Mr. Jack Dawson",
    "Miss Rose DeWitt Bukater", "Chief Martin Brody", "Captain Quint", "Miss Dorothy Gale", "Mr. Oscar Diggs",
    "Mr. Thomas Anderson", "Mlle Trinity", "Mr. Rhett Butler", "Mr. Travis Bickle", "Mr. Tony Montana",
    "Mr. Forrest Gump", "Mr. Bilbo Baggins", "Mr. Samwise Gamgee", "Mr. Rick Blaine", "Miss Ilsa Lund",
    "Mr. Norman Bates", "Mr. J. Bond", "Dr. Emmett Brown", "Mr. Marty McFly", "Master Cole Sear",
    "Dr. Malcolm Crowe", "Mrs. Sarah Connor", "Mr. Kyle Reese", "Mr. Han Solo", "Princess Leia Organa",
    "Mr. Obi-Wan Kenobi", "Captain Jim Lovell", "Lord Eddard Stark", "Mr. Jon Snow", "Mr. Waldo",
    "Mr. Keyser Soze", "Mr. Charles Chaplin",
    # games
    "Signor Mario Mario", "Signor Luigi Mario", "Princess Peach Toadstool", "Mr. Link", "Princess Zelda",
    "Mr. Gordon Freeman", "Miss Chell", "Dr. Ivo Robotnik", "Mr. Ryu", "Mr. Ken Masters", "Miss Chun-Li",
    "Mr. Fox McCloud", "Mr. Solid Snake", "Mr. Leeroy Jenkins", "M. Pac-Man", "Mr. Alexey Pajitnov",
    "Lady Lara Croft",
    # Kaamelott
    "Perceval de Galles", "Karadoc de Vannes", "Arthur Pendragon", "Lancelot du Lac", "Leodagan de Carmelide",
    "M. Merlin", "Bohort de Gaunes", "Dame Guenievre", "Dame Seli", "Pere Blaise", "M. Kadoc", "M. Venec",
    "Yvain de Carmelide", "Gauvain des Orcades",
    # the Belle Epoque, books and paintings
    "M. Marcel Proust", "M. Phileas Fogg", "M. Gustave Eiffel", "Mme Marie Curie", "Mlle Gabrielle Chanel",
    "Senor Pablo Picasso", "M. Rene Magritte", "Mr. Harry Houdini", "M. Gaston Leroux", "M. Camille Flammarion",
    "M. Auguste Lumiere", "M. Louis Lumiere", "M. Athos", "M. Porthos", "M. Aramis", "Mme Lisa Gherardini",
    "M. Obelix", "M. Georges Melies", "Mme Sarah Bernhardt", "M. Claude Monet", "Captain Nemo",
    "M. Jean Valjean", "Inspector Javert", "Mlle Cosette", "M. Cyrano de Bergerac", "M. Edmond Dantes",
    # Cluedo
    "Colonel Mustard", "Mrs. Peacock", "Professor Plum", "Miss Scarlett", "Reverend Green", "Mrs. White",
]
WITNESSES = ["a chambermaid", "a passer-by", "the night cook", "a flower seller", "a cab driver"]   # unnamed: no census row
TEL_WORDS = ["ARRIVE", "TOMORROW", "STOP", "SEND", "MONEY", "LOVE", "MOTHER", "ILL", "TRAIN",
             "DELAYED", "CONTRACT", "SIGNED", "REGARDS", "WEATHER", "FINE", "BUY", "SELL", "SHARES"]
# Noise reads like a real, tired Prefecture: famous lines, famous people, anachronisms on purpose.
# Keep it noise: no cast name, no sapphire, no balcony, no plate prefix, no suite price rank.
REPORT_TEXT = [
    "A tall stranger in dark glasses took the hat stand and promised he would be back.",
    "A man in a cape asked the doorman for Rosebud, then left without his sledge.",
    "Monsieur Proust reports a madeleine missing from his tea. He is writing seven volumes about it.",
    "A black cat crossed the street twice, exactly the same way. Nothing else seemed wrong.",
    "A gentleman with a very small moustache stole a bread roll and did a little dance with it.",
    "A child claims a man made him an offer he could not refuse: a sou for a pear.",
    "Monsieur Eiffel reports that someone has again tried to buy his tower. It is not for sale.",
    "A young woman in glass slippers left one on the stairs at midnight. Kept at the desk.",
    "An inventor reports his flying machine flew. The complaint is from the neighbour whose roof it met.",
    "A man shouted that he was the king of the world from the bow of a barge on the Seine.",
    "Three musketeers refused to pay for four meals. One for all, they said.",
    "Madame Curie reports that her notebook glows in the dark. No crime, but the constable was nervous.",
    "A gentleman in a bowler hat insists this is not a pipe. The pipe was stolen.",
    "A sailor asked for a bigger boat after seeing a fish in the Tuileries pond.",
    "A tourist from Kansas lost her dog and her way. She keeps repeating there is no place like home.",
    "A man knocked on every door in the street asking whether anyone had seen Waldo.",
    "A wig was taken off the head of a judge in broad daylight. The judge saw nothing.",
    "A painter from Malaga complains the police have made his portrait look too much like a person.",
    "An umbrella went missing. The owner is certain it will rain as soon as he says so.",
    "A tenant has been playing the same four notes on the piano since Tuesday.",
    "Winter is coming, says the coal merchant, who wants his unpaid bill settled first.",
    "A clown was reported for frightening the pigeons. The pigeons have declined to press charges.",
    "A man tried to pay for his soup with a banknote from the year 2000.",
    "A gentleman with a lightsabre, he said, cut a baguette in half. It was a cane.",
    "Mademoiselle Chanel reports a black dress stolen. She says a simple one will do, and has already cut another.",
    "A bicycle vanished outside a cafe. The owner keeps asking: where is my mind.",
    "Somebody painted a moustache on a portrait of a lady in the Louvre. Again.",
    "A man insists he saw a train arrive at the station and that the audience ran away screaming.",
    "A goose escaped from Les Halles and has taken over the Pont Neuf. It is winning.",
    "Two gentlemen settled a duel with scissors and paper. Nobody chose rock.",
    "Monsieur Verne reports he has been around the world in eighty days and would like his deposit back.",
    "A man keeps asking the time and replying himself: it is later than you think.",
    "A trunk of left boots was found. The right boots are being sought separately.",
    "A lady reports her parrot now says only one thing, which the constable declined to write down.",
    "A street singer was told this was fine by a dog sitting in a burning cafe.",
    "A delivery of snails escaped. The owner reports they were last seen very near.",
    "A mime was arrested for disturbance. He has refused to say a word in his defence.",
    "Someone swapped all the numbers on the doors of a staircase. Postmen in despair.",
    "A man in a tin suit asked for oil and a heart. Sent to the Prefecture of Kansas.",
    "A houseboat was lost at sea. It was moored in the Canal Saint-Martin.",
    "No witness. The reporting party asks us to keep calm and carry on.",
    "A pickpocket returned a wallet, apologised, and took the umbrella instead.",
    # video games
    "A plumber in red overalls jumped on every mushroom at Les Halles. He says the princess is in another castle.",
    "An old man in a cave gave a boy a sword, saying it is dangerous to go alone. Sword confiscated.",
    "A baker reports that the cake in his window is a lie. It is plaster. The customer wants his sou back.",
    "A blue hedgehog ran through the Tuileries in a great hurry, collecting gold coins.",
    "Crates fell from a cart in odd shapes and fitted perfectly into a gap. The whole row vanished.",
    "A man in a white jacket shouted Hadouken at a street lamp. The lamp is unharmed.",
    "An aviator was told to do a barrel roll over the Champ de Mars. He did two.",
    "A round yellow gentleman ate every cherry at the market and fled from four ghosts.",
    "A soldier shouted Leeroy Jenkins and charged a pastry shop alone. The pastry shop won.",
    "A man with a cardboard box over his head crept past the guard. The guard saw a box.",
    # Kaamelott
    "A knight named Perceval counted the missing forks: one, two, three, fourteen. C'est pas faux, he says.",
    "A gentleman named Karadoc refused to make a statement before he had eaten. Le gras, c'est la vie.",
    "Six knights held a round table at a brasserie for six hours and ordered one soup between them.",
    "A man in armour asked every passer-by for the Graal. He was sent to the Bon Marche, second counter on the left.",
    "A Welshman painted Pays de Galles independant on the Pont Alexandre III. Twice.",
    "A cook swears someone breathed on his compote. Faut pas respirer la compote, ca fait tousser.",
    "Two knights argued for an hour about the word cuillere. Nobody was hurt, but a fork was bent.",
    "A king complains that his knights say Sire, Sire, and then nothing at all. Filed out of pity.",
    "A lady rose out of the Seine and asked the way to Brittany. The bargeman has taken the pledge.",
    "A druid brewed something that turned the concierge's cat green. The cat is proud of it.",
]
INTERVIEW_TEXT = [
    "I saw nothing, monsieur. I was asleep, and dreaming of a much better hotel.",
    "Frankly, my dear inspector, I do not give a damn. I was playing cards.",
    "I see dead people, monsieur. Mostly the guests at breakfast.",
    "Houston? Who is Houston? I have a problem, yes: my soup is cold.",
    "Here is looking at you, monsieur. And no, I did not look at anything else.",
    "I was at the Moulin Rouge until the can-can ended. Then I was at the Moulin Rouge until it started again.",
    "Elementary, inspector. It was the butler. We do not have a butler.",
    "Show me the money and I will show you my memory. No? Then I remember nothing.",
    "I heard a dog barking. Then a second dog. Then they were both barking at me.",
    "Monsieur Houdini stayed in my room last week. I have not found the door since.",
    "To the Opera and beyond, monsieur. I sleep through the second act, always.",
    "May the force of the law be with you. It was not with me: somebody drank my cognac.",
    "I only saw a man eating a very large sandwich. It is not a crime, I hope?",
    "One does not simply walk into the Ritz after midnight, monsieur. I tried.",
    "I was reading Monsieur Leroux's new mystery. The yellow room was locked. So was mine.",
    "Say hello to my little friend, monsieur. He is a poodle. He saw nothing either.",
    "I was counting the stars from the roof with Monsieur Flammarion. We got to eleven.",
    "The butler did it, the gardener did it, my mother-in-law did it. Pick one.",
    "I was on the telephone all night. Nobody answered. It is a new invention.",
    "You talking to me? You talking to me? Then I was in bed, monsieur.",
    "Keep your friends close and your umbrellas closer. Mine was stolen last week.",
    "It is not a bug, monsieur, it is a feature of the building. The pipes sing at night.",
    "I asked the cat. The cat looked at me as if I were the suspect.",
    "Life is like a box of bonbons, monsieur. Mine was empty before I arrived.",
    "I was dancing the tango with a Brazilian aviator. He says he flew first. The Americans disagree.",
    "I heard someone humming. Very badly. It may have been me.",
    "There is no spoon, monsieur. The Ritz has three hundred of them and I counted.",
    "Nobody expects a witness to see anything. I did not disappoint.",
    "I woke up, I checked my watch, I went back to sleep. A perfect night.",
    "I was writing postcards to my aunt in Lyon. Eleven. She never replies.",
    "Monsieur Picasso was drawing on the tablecloth again. The waiter wants it framed.",
    "I had a ticket for the Titanic last month and missed the boat. Best mistake of my life, monsieur.",
    "The only thing I saw was a very tall hat. The man under it was very short.",
    "I was at the cinematograph. A train came straight at us. I have not recovered.",
    "Winter is not coming, monsieur, it is May. I was on the terrace.",
    "I told the constable everything and the constable told me to go home. So I went home.",
    "I was trying to teach my parrot to say Vive la Republique. It prefers something shorter.",
    "Nothing to report. I have not been this bored since the Exposition of 1900.",
    "I saw a man with a moustache. Then a woman with a moustache. It was a very strange party.",
    "Ask my lawyer. My lawyer says ask my wife. My wife says ask my lawyer.",
    "I had one job, monsieur: to wake the gentleman in the morning. I overslept.",
    "Bond, Jean Bond. I was stirring, not shaking, a very quiet drink at the bar.",
    # video games
    "I used to be a night porter like you, monsieur. Then I took an arrow to the knee.",
    "Hey, listen! Hey! That is all my neighbour's canary says, monsieur, all night long.",
    "Stay a while and listen, inspector. No? Nobody ever stays.",
    "All your base are belong to us, the telegram said. My cousin cannot spell.",
    "Up, up, down, down, left, right, left, right. That is how I climb the stairs after champagne.",
    "War never changes, monsieur. Neither does the soup here.",
    "Would you kindly stop asking me questions? Ah. That one I cannot refuse.",
    "Finish him, the crowd shouted at the boxing. I finished my drink instead.",
    "Snake? Snake?! No, monsieur, it was a garden hose. I screamed anyway.",
    "Press F to pay respects, the waiter said. I do not know where F is. I paid in francs.",
    # Kaamelott
    "C'est pas faux, monsieur. I did not understand the question, but c'est pas faux.",
    "On en a gros, inspector. That is the whole of my statement.",
    "I do not talk before I eat, monsieur. Come back after the cheese.",
    "C'est pas moi qui explique mal, monsieur. It is the others who listen badly.",
    "Sire, Sire! Oh, pardon, you are an inspector. It is the hat.",
    "I was looking for the Graal all night. I found a very nice cheese instead.",
    "Le gras, c'est la vie. I was in the kitchen, monsieur, the whole night.",
    "My friend Perceval says it happened at three o'clock or at fourteen. He counts in his own way.",
    "At our round table nobody listens, monsieur, so I came here to be ignored professionally.",
    "Pays de Galles independant! Pardon, monsieur, it slips out when I am tired.",
]


def _date(r, m0=1, m1=6):
    m = r.randint(m0, m1)
    d = r.randint(1, [31, 29, 31, 30, 31, 30][m - 1])
    return 19120000 + m * 100 + d


def _time(r):
    return r.randint(0, 23) * 100 + r.randint(0, 59)


def _name(r):
    return "%s %s" % (r.choice(FIRST), r.choice(LAST))


def english_date(d):
    """19120611 -> '11th of June': transcripts write dates the way witnesses say them."""
    day = d % 100
    suffix = "th" if 10 <= day % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    return "%d%s of %s" % (day, suffix, ["January", "February", "March", "April", "May", "June"][d // 100 % 100 - 1])


def _add_days(d, n):
    dt = datetime.date(d // 10000, d // 100 % 100, d % 100) + datetime.timedelta(days=n)
    return dt.year * 10000 + dt.month * 100 + dt.day


def fill_noise(conn, V, r):
    """Noise ids start at 100 in every table and skip the reserved planted ids (scatter_planted mixes them later)."""
    c = conn.cursor()
    c.executemany("INSERT INTO suite VALUES (?,?,?)",   # x01-x10 face the Place, x11-x25 the garden, the rest the courtyard
        [(s, s // 100, "Place Vendome" if s % 100 <= 10 else "garden" if s % 100 <= 25 else "courtyard") for s in SUITES])
    c.executemany("INSERT INTO address VALUES (?,?,?,?)",
        [(100 + i, r.randint(1, 120), r.choice(STREETS), r.randint(1, 20)) for i in range(1200)])
    c.executemany("INSERT INTO person VALUES (?,?,?,?,?,?)",
        [(100 + i, _name(r), r.choice(NATION), None if r.random() < 0.02 else r.randint(1840, 1894), r.choice(OCCUP),
          None if r.random() < 0.01 else r.randint(100, 1299)) for i in range(5000)])   # a few unknown births and homes
    reserved = {V["report_id"], V["compete_report_id"]}
    hotels = ["Hotel Ritz", "Hotel Meurice", "Grand Hotel"]
    c.executemany("INSERT INTO police_report VALUES (?,?,?,?,?,?)",
        [(i, _date(r, 5, 5) if r.random() < 0.35 else _date(r), "Paris",
          r.choice(hotels) if r.random() < 0.2 else r.choice(PLACES + hotels),
          r.choice(TYPES), r.choice(REPORT_TEXT))
         for i in range(100, 3100) if i not in reserved])
    # hotel: 200 suites (x01-x40 on 5 floors), back-to-back stays through Jan-Jun; floor = suite // 100
    rows, rid = [], 100
    for suite in SUITES:
        day = _add_days(19120101, r.randint(0, 9))   # each suite opens on its own day
        while day < 19120630:
            # mostly short stays, now and then a fortnight; six nights (Blakeney's and Grey's weeks) is common too
            nights = r.choices(range(1, 15), [14, 16, 14, 10, 8, 9, 6, 3, 2, 2, 1, 1, 1, 2])[0]
            out = _add_days(day, nights)
            price = {1: 30, 2: 120, 3: 80, 4: 60, 5: 45}[suite // 100] + r.randint(0, 25)
            if suite // 100 == 2 and r.random() < 0.15:   # a gala week on the second floor: dearer than Ashcombe's 190,
                price = r.randint(195, 260)               # so ch2's ORDER BY price needs the date filter too
            rows.append((rid, r.choice(GUESTS), suite, suite // 100, price, day, out))
            rid += 1
            day = _add_days(out, r.choices([0, 1, 2, 3, 5, 8, 12], [40, 20, 12, 10, 8, 6, 4])[0])   # empty nights between guests
    c.executemany("INSERT INTO hotel_register VALUES (?,?,?,?,?,?,?)", rows)
    c.executemany("INSERT INTO interview VALUES (?,?,?,?)",
        [(100 + i, r.choice(WITNESSES) if r.random() < 0.03 else r.choice(GUESTS), _date(r, 5, 5), r.choice(INTERVIEW_TEXT))
         for i in range(600)])
    plates = ["75-%04d" % r.randint(1000, 9999) for _ in range(400)] + \
             ["%s%03d" % (V["plate_prefix"], r.randint(100, 999)) for _ in range(40)]
    plates = [p for p in plates if p not in (V["plate"], V["compete_plate"])]
    # fares are mostly in francs; tourists pay a coin or two of their own (the ch3 cab is paid in pounds)
    cur = lambda: r.choices(["franc", "pound", "dollar", "mark"], [94, 3, 2, 1])[0]
    c.executemany("INSERT INTO cab_ride VALUES (?,?,?,?,?,?,?,?)",
        [(100 + i, r.choice(plates), _date(r, 5, 5), _time(r), r.choice(PLACES),   # one fare in twenty ends at a station or a square
          r.choice(PLACES) if r.random() < 0.05 else "%d %s" % (r.randint(1, 120), r.choice(STREETS)),
          *((r.randint(2, 15), "franc") if k == "franc" else (r.randint(1, 3), k)))
         for i, k in ((i, cur()) for i in range(20000))])
    acct_ids = [i for i in range(100, 4100) if i not in V["accounts"]]
    c.executemany("INSERT INTO bank_account VALUES (?,?,?)",
        [(i, None if r.random() < 0.05 else r.randint(100, 5099),   # ~5% bearer accounts: no owner, like the shells
          r.choice(["Credit Lyonnais", "Societe Generale", "Banque de Paris", "Comptoir National"]))
         for i in acct_ids])
    c.executemany("INSERT INTO bank_transaction VALUES (?,?,?,?,?,?)",
        [(100 + i, r.choice(acct_ids), r.choice(acct_ids), _date(r), r.randint(5, 900),
          r.choice(["transfer", "cheque", "deposit"])) for i in range(30000)])
    c.executemany("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)",
        [(i, r.choice(["Ritz", "Bourse", "Gare du Nord", "Opera", "Central"]), _date(r, 5, 5), _time(r),
          r.choice(GUESTS), r.choice(GUESTS), None, " ".join(r.choice(TEL_WORDS) for _ in range(r.randint(4, 9))))
         for i in range(100, 3100) if i not in (V["night_telegram_id"], V["compete_telegram_id"])])
    c.executemany("INSERT INTO room_service VALUES (?,?,?,?,?,?)",
        [(100 + i, r.choice(SUITES), _date(r, 5, 5), _time(r), *r.choice(ITEMS)) for i in range(5000)])
    c.executemany("INSERT INTO train_ticket VALUES (?,?,?,?,?)",
        [(100 + i, r.randint(100, 5099), _date(r, 5, 6), r.choice(["Boat Train 9:15", "Nord Express", "Sud Express", "Orient Express"]),
          r.choice(["London", "Berlin", "Madrid", "Vienna", "Calais", "Lille"])) for i in range(2000)])
    c.executemany("INSERT INTO luggage VALUES (?,?,?,?,?)",
        [(100 + i, r.randint(100, 2099), "%s-%d" % (r.choice("ABCD"), r.randint(1, 9)), r.choice(GUESTS), r.randint(8, 60))
         for i in range(3000)])
    c.executemany("INSERT INTO lift_log VALUES (?,?,?,?,?,?)",
        [(100 + i, _date(r, 5, 5), _time(r), s // 100, s, r.choice(["up", "down"]))
         for i, s in ((i, r.choice(SUITES)) for i in range(10000))])
    conn.commit()


CAST_PERSONS = [  # id, name, nationality, born, occupation  (address_id set in plant_part1)
    (1, "Lord Ashcombe", "English", 1861, "peer"),
    (2, "Paul Sernine", "French", 1874, "rentier"),
    (3, "Horace Velmont", "French", 1870, "painter"),
    (4, "Raul Ortega", "Argentine", 1868, "cattle baron"),
    (5, "Ines de Almagro", "Spanish", 1879, None),
    (6, "Rupert Blakeney", "English", 1872, "gentleman"),
    (7, "Ernest Grimaud", "French", 1858, "jeweller"),
    (8, "Marcel Duroc", "French", 1880, "night porter"),
    (9, "Comtesse de Cagliostro", "Italian", 1875, None),
    (10, "Mr. Grey", "English", 1872, "rentier"),   # not a second gentleman: the census must not pair him with Blakeney (audit S5)
    (11, "Ganimard", "French", 1855, "inspector"),
    (12, "Minou Ganimard", "French", 1908, "cat"),
]
SUITES = [f * 100 + n for f in range(1, 6) for n in range(1, 41)]   # the hotel: 200 suites, floor = suite // 100
FLOOR2 = [202, 204, 206, 208, 210, 212, 216, 218, 220, 222, 224]


def book(c, rid, name, suite, price, day, out):   # a planted stay: whoever the noise had put in that suite then leaves
    c.execute("DELETE FROM hotel_register WHERE suite=? AND checkin<? AND checkout>?", (suite, out, day))
    c.execute("INSERT INTO hotel_register VALUES (?,?,?,?,?,?,?)", (rid, name, suite, suite // 100, price, day, out))


def plant_part1(conn, V, r):
    c = conn.cursor()
    T, E = V["theft_date"], V["eve_date"]
    rc = random.Random(V["seed"] * 31 + 7)   # the compete variants draw from their own stream, so learn's noise keeps its draws
    # --- people and addresses of the cast; noise must not share the fence's address
    c.execute("UPDATE address SET number = number + 200 WHERE number=? AND street=?", (V["fence_number"], V["fence_street"]))
    c.execute("INSERT INTO address VALUES (1,?,?,9)", (V["fence_number"], V["fence_street"]))
    for pid, name, nat, born, occ in CAST_PERSONS:
        c.execute("INSERT INTO person VALUES (?,?,?,?,?,?)", (pid, name, nat, born, occ, r.randint(100, 1299)))
    # boarding house at the fence's address: 5 tenants, one jeweller
    c.execute("UPDATE person SET address_id=1 WHERE id=7")
    for i in range(4):
        c.execute("INSERT INTO person VALUES (?,?,?,?,?,1)",
                  (13 + i, _name(r), "French", r.randint(1850, 1890), r.choice(["clerk", "seamstress", "waiter", "student"])))
    # --- compete ch5: a second address, a second jeweller (name is noise-safe, see COMPETE_FENCE_NAMES)
    c.execute("UPDATE address SET number = number + 200 WHERE number=? AND street=?",
              (V["compete_fence_number"], V["compete_fence_street"]))
    c.execute("INSERT INTO address VALUES (2,?,?,9)", (V["compete_fence_number"], V["compete_fence_street"]))
    #     The fence gives no trade (NULL) and is the one tenant who gave the police a statement; the jeweller there
    #     never did, and a second tenant gives no trade either, so neither occupation filter finds him.
    c.execute("INSERT INTO person VALUES (18,?,?,?,NULL,2)",
              (V["compete_fence_name"], r.choice(NATION), r.randint(1850, 1890)))
    for i in range(4):
        occ = r.choice(["clerk", "seamstress", "waiter", "student"])
        name = _name(r)
        if i == 1:   # the other tenant with no trade
            name = plot.COMPETE_TENANT_NAMES[V["seed"] % len(plot.COMPETE_TENANT_NAMES)]
        c.execute("INSERT INTO person VALUES (?,?,?,?,?,2)",
                  (19 + i, name, "French", r.randint(1850, 1890), ("jeweller", None, occ, occ)[i]))
    c.execute("INSERT INTO interview VALUES (5,?,19120520,?)", (V["compete_fence_name"],
        "I came of my own accord, monsieur. A respectable man has nothing to hide. "
        "I mend watches, I pay my rent on the first of the month, and I sleep at night."))
    season = V["seed"] != 1912   # compete's own witnesses (Morand, Lagarde) exist only in a season's archive: learn
    #                             never tells their story, and Lagarde's cab would read as a better lead (review R2-6)
    for pid, name, born, occ in ((25, "Hippolyte Morand", 1864, "night manager"), (26, "Firmin Lagarde", 1871, "despatcher"))[:2 * season]:
        c.execute("INSERT INTO person VALUES (?,?,'French',?,?,NULL)", (pid, name, born, occ))   # compete witnesses
    # --- ch1: the report (no noise theft at the Ritz that day)
    c.execute("DELETE FROM police_report WHERE place='Hotel Ritz' AND date=? AND type='theft'", (T,))
    c.execute("INSERT INTO police_report VALUES (?,?,?,?,?,?)",
        (V["report_id"], T, "Paris", "Hotel Ritz", "theft",
         "A sapphire known as the Blue Star was taken from the second-floor suite of the Comtesse de Cagliostro. "
         "At 02:10 the night porter {porter} heard the lift. The thief came over the balcony of the "
         "neighbouring suite, the most expensive one on the floor. A calling card signed A. L. on the pillow.".format(**V)))
    c.execute("INSERT INTO interview VALUES (2,?,?,?)", ("Marcel Duroc", T,
        "I sat at my desk in the lobby all night, monsieur, from the evening of Friday the 17th of May 1912. "
        "At ten past two I heard the lift. That is after midnight, so for your files it was already Saturday, "
        "the 18th of May 1912. The inspector likes his dates exact."))
    # decoy Ritz reports: the eve (a student who files the night under the 17th), the same day, the same week
    c.execute("INSERT INTO police_report VALUES (4,?,?,?,?,?)", (E, "Paris", "Hotel Ritz", "theft",
        "A bottle of Pommery 1906 taken from a room-service trolley on the first floor. Drunk on the spot, by the smell."))
    c.execute("INSERT INTO police_report VALUES (5,?,?,?,?,?)", (T, "Paris", "Hotel Ritz", "disturbance",
        "A guest sang in the bath until the small hours. The guest is a tenor. The complaint is from a baritone."))
    c.execute("INSERT INTO police_report VALUES (6,19120516,'Paris','Hotel Ritz','fraud',?)",
        ("A gentleman paid his bar bill with a cheque drawn on the Bank of Monte Carlo. There is no such bank.",))
    c.execute("INSERT INTO police_report VALUES (?,?,?,?,?,?)", (3500, 19120503, "Paris", "Hotel Ritz", "lost property", "Umbrella, black, with a duck's head. Reported by a Senora."))
    c.execute("INSERT INTO police_report VALUES (?,?,?,?,?,?)", (3600, 19120611, "Paris", "Hotel Ritz", "theft", "Silver spoon. The guest denies everything and keeps the spoon."))
    # the Comtesse, sapphires and a Blue Star appear elsewhere too, so a LIKE search on them is no shortcut to the report
    for rid, d, place, typ, text in [
            (3700, 19120503, "Hotel Ritz", "lost property", "A pair of gloves left by the Comtesse de Cagliostro in the Salon d'Ete. Returned with thanks."),
            (3710, 19120519, "Hotel Ritz", "theft", "A paste copy of the Blue Star, the sapphire of the Comtesse de Cagliostro, taken from a jeweller's case in the lobby."),
            (3720, 19120522, "Opera", "theft", "A sapphire ring taken from a box at the Opera. The owner suspects her husband."),
            (3730, 19120601, "Hotel Meurice", "fraud", "A man sells the Blue Star at a tenth of its price. He has sold it three times this week."),
            (3740, 19120509, "Grand Hotel", "disturbance", "A racehorse named Blue Star was led through the lobby. The owner insists it had a reservation."),
            (3750, 19120527, "Hotel Ritz", "lost property", "The Comtesse de Cagliostro reports a lost fan. Found in her own suite, under a calling card."),
            # and so do the report's own words (balcony, porter, lift, A. L., Duroc, Marcel, thief, heard the lift), so LIKE on them is no shortcut either
            (3760, 19120517, "Hotel Ritz", "theft", "The night porter, Marcel Duroc, reports a ham taken from a second-floor balcony. The thief is thought to be a cat."),
            (3770, 19120516, "Hotel Ritz", "theft", "A silk glove taken from the lift at ten past two, marked A. L. in red thread. The Comtesse heard nothing from the neighbouring suite, and the staff know nothing."),
            (3780, 19120519, "Hotel Ritz", "theft", "Mme Duroc, laundress, reports a pillowcase taken from her cart. A calling card was left in its place."),
            (3790, 19120517, "Hotel Ritz", "theft", "A card case taken from the cloakroom. The calling cards inside were signed A. L. and are worthless."),
            (3800, 19120602, "Hotel Ritz", "disturbance", "A guest rang for the lift forty times in one night. The night porter heard the lift each time and wishes to be transferred.")]:
        c.execute("INSERT INTO police_report VALUES (?,?,?,?,?,?)", (rid, d, "Paris", place, typ, text))
    # --- compete ch1: the Meurice burglary. The night manager gives his night with a day either side, and says it was
    #     no disturbance. Every Meurice report of those three days is planted: the burglary at one edge (filed by the
    #     constable as vandalism, nothing being taken, so type = 'burglary' misses it and only the exclusion keeps it),
    #     a disturbance on it and one on the night itself, nothing on the other edge; the ground-floor burglary falls a
    #     day outside. So the window alone gives three rows, the exclusion alone dozens, the old single date nothing.
    c.execute("DELETE FROM police_report WHERE place='Hotel Meurice' AND date BETWEEN ? AND ?",
              (V["compete_night_lo"], V["compete_night_hi"]))
    c.execute("DELETE FROM police_report WHERE place='Hotel Meurice' AND date=? AND type='burglary'", (V["compete_window_burglary_date"],))
    c.execute("INSERT INTO police_report VALUES (?,?,'Paris','Hotel Meurice','vandalism',?)",
        (V["compete_report_id"], V["compete_report_date"],
         "A window forced on the third floor, in the room priced just below the two finest suites. Nothing taken."))
    # the night manager files other reports too, so LIKE '%manager%' or '%window%' is no shortcut
    for rid, d, typ, text in [
            (3810, 19120604, "disturbance", "The night manager reports a guest who rang for champagne at four in the morning, then denied it."),
            (3820, V["compete_window_burglary_date"], "burglary", "The night manager reports a ground-floor window forced. Only a hat was taken, returned the next day."),
            (3830, V["compete_night"], "disturbance", "The night manager reports a cellist practising in the corridor until dawn. The cellist reports the night manager."),
            (3840, V["compete_report_date"], "disturbance", "The night manager reports two guests quarrelling over a taxi in the courtyard. Both went home on foot."),
            (3850, 19120605, "theft", "A silver ice bucket taken from one of the two bridal suites, just below the roof. Found the next morning in a cellist's case.")]:   # LIKE '%suite%'
        c.execute("INSERT INTO police_report VALUES (?,?,?,?,?,?)", (rid, d, "Paris", "Hotel Meurice", typ, text))
    if season: c.execute("INSERT INTO interview VALUES (3,?,?,?)", ("Hippolyte Morand", V["compete_night"],
        "I am the night manager of the Meurice, monsieur, and I found the damage myself. Write the night of the "
        "{}, or a day either side: the Meurice clocks and the Prefecture's have not agreed since the Exposition. "
        "And whatever your constables call it, it was no disturbance.".format(english_date(V["compete_night"]))))
    # --- ch2: the six suspects on floor 2, 15-22 May; the neighbour pays the most
    c.execute("DELETE FROM hotel_register WHERE floor=2 AND checkin<19120522 AND checkout>19120515")
    others = [s for s in FLOOR2 if s not in (V["neighbour_suite"], V["lupin_suite"], V["ortega_suite"])]
    stays = [("Lord Ashcombe", V["neighbour_suite"], 190), ("Rupert Blakeney", V["lupin_suite"], 150),
             ("Raul Ortega", V["ortega_suite"], 140), ("Paul Sernine", others[0], 160),
             ("Horace Velmont", others[1], 175), ("Ines de Almagro", others[2], 155),
             ("Comtesse de Cagliostro", others[4], 180)]   # the victim, 210 in learn mode: a stay, never the dearest
    for i, (name, suite, price) in enumerate(stays):
        c.execute("INSERT INTO hotel_register VALUES (?,?,?,2,?,?,?)", (1 + i, name, suite, price, 19120515, 19120522))
    # --- compete ch2: the third floor the night of the 17th. A royal pair shares the top price, the thief's room is
    #     just below (OFFSET 2), the rest is noise (80-105). A gala in March is dearer still, so the date is needed.
    royal = rc.sample([s for s in range(303, 341) if s != V["compete_suite2"]], 5)
    book(c, 40, rc.choice(GUESTS), royal[0], 240, 19120515, 19120519)
    book(c, 41, rc.choice(GUESTS), royal[1], 240, 19120516, 19120520)
    book(c, 42, rc.choice(GUESTS), V["compete_suite2"], V["compete_suite2_price"], 19120514, 19120519)
    for k, price in enumerate((255, 270, 290)):
        book(c, 43 + k, rc.choice(GUESTS), royal[2 + k], price, 19120304, 19120309)
    book(c, 46, rc.choice(GUESTS), rc.randint(101, 140), 310, 19120516, 19120518)   # a grand duke on the first floor: the floor is needed too
    free3 = [s for s in range(303, 341) if s != V["compete_suite2"] and s not in royal]
    for k, d in enumerate((19120402, 19120423)):   # dearer than his room yet below the pair, other weeks: the date is needed
        book(c, 50 + k, rc.choice(GUESTS), rc.choice(free3), rc.randint(V["compete_suite2_price"] + 1, 239), d, _add_days(d, 4))
    # --- ch3: the interview and the cab; the solution's WHERE must match this DELETE
    c.execute("INSERT INTO interview VALUES (1,?,?,?)", ("Lord Ashcombe", T,
        "I was at the Opera until one, and back at the Ritz and asleep before two. My valet, who sleeps less, had stepped "
        "out on the Place Vendome for a cigarette when a man in an English coat came out of the hotel by the service door "
        "and took a motor-cab in the square. He says the plate began with {plate_prefix}, the rest he could not read. "
        "The fellow paid the driver before he climbed in, in English coins.".format(**V)))
    c.execute("DELETE FROM cab_ride WHERE date=? AND pickup='Place Vendome' AND time>=200 AND plate LIKE ?", (T, V["plate_prefix"] + "%"))
    c.execute("DELETE FROM cab_ride WHERE date=? AND currency='pound' AND plate LIKE ?", (T, V["plate_prefix"] + "%"))
    # decoys: same prefix that night from the Opera in francs, and paid in pounds from Vendome the evening before
    c.execute("INSERT INTO cab_ride VALUES (2,?,?,140,'Opera',?,5,'franc')", (V["plate_prefix"] + "107", T, "3 rue Blanche"))
    c.execute("INSERT INTO cab_ride VALUES (3,?,?,2310,'Place Vendome',?,1,'pound')", (V["plate_prefix"] + "290", E, "9 rue Royale"))
    # and a second plate with that prefix leaves the Place Vendome after the lift, in francs: the valet's square is no shortcut
    c.execute("INSERT INTO cab_ride VALUES (4,?,?,230,'Place Vendome',?,7,'franc')", (V["plate_prefix"] + ("563" if V["plate"][-3:] != "563" else "564"), T, "18 rue de Clichy"))
    # and two other plates take pound fares from the Place Vendome around the lift, either side of the night cab's
    # 02:15: the square, the coins and the hour without the plate's prefix leave three, first or last (review R2-5)
    c.execute("INSERT INTO cab_ride VALUES (5,'75-4618',?,212,'Place Vendome','9 rue Royale',2,'pound')", (T,))
    c.execute("INSERT INTO cab_ride VALUES (6,'75-7136',?,240,'Place Vendome','3 rue Blanche',1,'pound')", (T,))
    # --- compete ch3: the rival despatcher is sure of two figures, the start and the figure before the last, so the
    #     plate needs LIKE with _ ('75-9_7_'). That night no other plate fits both; one fits the start alone (and drops
    #     at Gare Saint-Lazare, where the old variant looked), one the figure alone; a plate fitting both rides other days.
    if season: c.execute("INSERT INTO interview VALUES (4,?,?,?)", ("Firmin Lagarde", T,
        "One of our cabs took a fare that night, the 18th of May in our book, and its driver has vanished. His night sheet is torn: "
        "the plate began with {compete_plate_prefix} and the figure before the last was a {lagarde_figure}. The rest is gone.".format(**V)))
    pre, fig = V["compete_plate_prefix"], V["lagarde_figure"]
    c.execute("DELETE FROM cab_ride WHERE date=? AND (plate LIKE ? OR (dropoff='Gare Saint-Lazare' AND plate LIKE ?))",
              (T, V["compete_plate_pattern"], pre + "%"))
    digit = lambda *no: rc.choice([d for d in "0123456789" if d not in no])
    start_only = pre + digit() + digit(fig) + digit()
    figure_only = "75-" + digit("9") + digit() + fig + digit()
    both = pre + digit() + fig + digit()
    while both == V["compete_plate"]:
        both = pre + digit() + fig + digit()
    for i, (plate, d, t, drop) in enumerate([(start_only, T, 305, "Gare Saint-Lazare"), (figure_only, T, 250, "Gare du Nord"),
                                             (both, 19120516, 1420, "Opera"), (both, 19120520, 1110, "Place Vendome")]):
        c.execute("INSERT INTO cab_ride VALUES (?,?,?,?,?,?,?,?)",   # that night all three leave Place Vendome, like the Ritz cab
                  (30100 + i, plate, d, t, "Place Vendome" if d == T else rc.choice(PLACES), drop, rc.randint(2, 12), "franc"))
    # --- ch4: that cab's week: fence address 3 times by day (the night ride stops short, in Montmartre: "where did it
    #     go that night" is no shortcut), two other addresses twice, 54 once
    week = [19120513, 19120514, 19120515, 19120516, 19120517, 19120519]
    rides = [("Montmartre", T, 215, "Place Vendome"), (V["fence_address"], 19120513, 1630, None), (V["fence_address"], 19120514, 1030, None),
             (V["fence_address"], 19120516, 1715, None),
             ("12 rue de la Paix", 19120513, 900, None), ("12 rue de la Paix", 19120515, 1800, None),
             ("40 boulevard Haussmann", 19120517, 1100, None), ("40 boulevard Haussmann", 19120519, 1500, None)]
    seen = {x[0] for x in rides}
    while len(rides) < 61:
        drop = "%d %s" % (r.randint(50, 120), r.choice(STREETS))
        if drop not in seen:
            seen.add(drop)
            rides.append((drop, r.choice(week), _time(r), None))
    for i, (drop, d, t, pick) in enumerate(rides):
        fare = (1, "pound") if d == T else (r.randint(2, 12), "franc")   # the night ride: the English coins
        c.execute("INSERT INTO cab_ride VALUES (?,?,?,?,?,?,?,?)", (10 + i, V["plate"], d, t, pick or r.choice(PLACES), drop, *fare))
    # --- compete ch4: a second cab's week. The fence's address on three different days, never the 18th (the night ride,
    #     the cab's only fare that day, for ch3, goes to a door of its own: "where did it go that night" is no shortcut); a wedding brings it to one door four times on the 15th (COUNT(*) finds
    #     both, ORDER BY COUNT(*) the wedding); Gare de Lyon (a PLACES name, never a noise street) on two days of the
    #     week and one before it, so neither COUNT(DISTINCT date) >= 2 nor dropping the week works; single fares besides.
    wedding = V["compete_fence_address"]
    while wedding in (V["compete_fence_address"], V["fence_address"]):
        wedding = "%d %s" % (rc.randint(50, 120), rc.choice(STREETS))
    night = wedding
    while night in (V["compete_fence_address"], V["fence_address"], wedding):
        night = "%d %s" % (rc.randint(50, 120), rc.choice(STREETS))
    rides_c = [(night, T, 300), (V["compete_fence_address"], 19120514, 1100),
               (V["compete_fence_address"], 19120516, 900), (V["compete_fence_address"], 19120519, 1830),
               (wedding, 19120515, 1400), (wedding, 19120515, 1430), (wedding, 19120515, 1610), (wedding, 19120515, 1750),
               ("Gare de Lyon", 19120515, 1000), ("Gare de Lyon", 19120517, 1600), ("Gare de Lyon", 19120505, 1200)]
    seen = {x[0] for x in rides_c} | {V["fence_address"]}
    while len(rides_c) < 34:
        drop = "%d %s" % (rc.randint(50, 120), rc.choice(STREETS))
        if drop not in seen:
            seen.add(drop)
            rides_c.append((drop, rc.choice([d for d in week if d != T]), _time(rc)))
    for i, (drop, d, t) in enumerate(rides_c):
        c.execute("INSERT INTO cab_ride VALUES (?,?,?,?,?,?,?,?)",
                  (30000 + i, V["compete_plate"], d, t, "Place Vendome" if d == T else rc.choice(PLACES), drop, rc.randint(2, 12), "franc"))
    # --- ch6: the fence pays his thief in three pieces, and the most of anyone paid in three. Decoys: the biggest
    #     single cheque (one payment), the biggest total (a weekly supplier, four payments), and another account paid
    #     in three small pieces. Decoy accounts are above 4000: the fence's noise payments never reach them.
    def fence_payments(account, shell, first_id, split, bank, decoys):
        c.execute("INSERT INTO bank_account VALUES (?,NULL,?)", (shell, bank))
        cheque, supplier, craftsman = decoys
        tx = [(shell, 19120516, split[0]), (shell, 19120517, split[1]), (shell, 19120518, split[2]),   # paid before the wire
              (cheque, 19120510, round(sum(split) * 0.625, -3))]
        tx += [(supplier, d, round(sum(split) * 0.3, -3)) for d in (19120504, 19120511, 19120518, 19120525)]
        tx += [(craftsman, d, a) for d, a in ((19120503, 2000), (19120514, 3000), (19120527, 2500))]
        for i, (cp, d, amt) in enumerate(tx):
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (first_id + i, account, cp, d, amt))
        return first_id + len(tx)
    c.execute("INSERT INTO bank_account VALUES (?,7,'Credit Lyonnais')", (V["fence_account"],))
    decoys = [i for (i,) in c.execute("SELECT id FROM bank_account WHERE id > 4000 ORDER BY id LIMIT 9")]
    nxt = fence_payments(V["fence_account"], V["shell_account"], 1, (15000, 15000, 10000), "Credit Lyonnais", decoys[:3])
    small = [i for i in range(100, 4000) if i not in V["accounts"]]   # never a fourth piece to a shell
    for i in range(20):
        c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')",
                  (nxt + i, V["fence_account"], r.choice(small), _date(r, 5, 5), r.randint(50, 900)))
    # --- compete ch6: a second fence pays his man in two equal halves in May. Decoys: three pieces (the learn shape,
    #     the most of the three-piece accounts), two unequal pieces (a bigger total than the halves), the biggest single
    #     cheque, the biggest total (four equal payments), small craftsman pieces, two equal halves in April, and
    #     single payments (MIN = MAX on their own).
    c.execute("INSERT INTO bank_account VALUES (?,18,'Societe Generale')", (V["compete_fence_account"],))
    c.execute("INSERT INTO bank_account VALUES (?,NULL,'Societe Generale')", (V["compete_shell_account"],))
    three, unequal, cheque, supplier, craftsman, april = decoys[3:9]
    tx = [(V["compete_shell_account"], 19120516, 13000), (V["compete_shell_account"], 19120518, 13000),
          (three, 19120508, 12000), (three, 19120509, 12000), (three, 19120510, 9000),
          (unequal, 19120512, 16000), (unequal, 19120519, 11000), (cheque, 19120510, 20000),
          (craftsman, 19120503, 2000), (craftsman, 19120514, 3000), (craftsman, 19120527, 2500),
          (april, 19120415, 8000), (april, 19120422, 8000)]
    tx += [(supplier, d, 10000) for d in (19120504, 19120511, 19120518, 19120525)]
    tx += [(cp, _date(rc, 5, 5), rc.randint(200, 900)) for cp in rc.sample(small, 8)]
    for i, (cp, d, amt) in enumerate(tx):
        c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (60 + i, V["compete_fence_account"], cp, d, amt))
    #     Two more accounts got two equal halves in May from other payers: without the fence, the halves are no tell.
    owned = [i for (i,) in c.execute("SELECT id FROM bank_account WHERE person_id IS NOT NULL AND id < 4000 ORDER BY id") if i not in V["accounts"]]
    bearer = [i for (i,) in c.execute("SELECT id FROM bank_account WHERE person_id IS NULL AND id < 4000 AND id NOT IN "
                                      "(SELECT counterparty_id FROM bank_transaction WHERE date BETWEEN 19120501 AND 19120531) ORDER BY id")]
    for k, cp in enumerate(rc.sample([b for b in bearer if b not in V["accounts"]], 2)):
        payer, amt = rc.choice(owned), rc.randint(8, 15) * 1000
        for j, d in enumerate((19120506 + k, 19120513 + k)):
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (85 + 2 * k + j, payer, cp, d, amt))
    # --- ch7: telegrams from the Ritz desk on the 18th.
    # Every Ritz wire of the 18th is planted, so the box counts are exact. Lupin's wire is in the AFTERNOON (15:10;
    # Saturday, the races at Longchamp: the quietest box, 36 wires), not at night, so guessing "a thief wires at night"
    # fails. Night 46 (45 initialled wires paid at the desk, no suite, so ch11 is untouched, and an R. lookalike at
    # 03:30), morning 48 (Ortega's own R. at 06:20), evening 44 (another R. lookalike at 21:05). The lookalikes read like
    # Lupin's (payment received, a drink, "first order before dawn"), so neither the hour nor the text gives his away:
    # only counting the boxes does.
    c.execute("DELETE FROM telegram WHERE office='Ritz' AND date=?", (T,))
    c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)",
        (V["night_telegram_id"], "Ritz", T, 1510, "R.", "Poste restante, Paris",   # no account, no E. G.: chapters 5-6
         None, "PAYMENT RECEIVED STOP {champagne} AS ALWAYS MY FIRST ORDER BEFORE DAWN STOP R".format(**V).upper()))   # would name it
    def clock(h0, h1):
        return r.randint(h0, h1 - 1) * 100 + r.randint(0, 59)
    places = ["Ritz, London", "Charvet, Place Vendome", "Halles, Pavillon 9", "Mme Duroc, Pantin", "Hotel de Paris, Monte Carlo",
              "Savoy, London", "Credit Lyonnais, Lyon", "Gare de Lyon, Paris", "Negresco, Nice", "Adlon, Berlin",
              "Waldorf-Astoria, New York", "Le Figaro, Paris", "Maxim's, Paris", "Opera, Vienna"]
    initials = [ch + "." for ch in "BCDEFGHJKLMNPSTVW"]
    for i in range(45):
        who = r.choice(initials)
        c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)", (20 + i, "Ritz", T, clock(0, 6), who, r.choice(places), None,
                  " ".join(r.choice(TEL_WORDS) for _ in range(r.randint(3, 6))) + " STOP " + who[0]))
    for i, (t, drink) in enumerate(((330, "POMMERY 1906"), (2105, "KRUG 1904"))):   # R. lookalikes in other boxes
        c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)", (66 + i, "Ritz", T, t, "R.", "Poste restante, Paris", None,
                  "PAYMENT RECEIVED STOP %s AS ALWAYS MY FIRST ORDER BEFORE DAWN STOP R" % drink))
    k = 0
    for h0, h1, n in ((6, 12, 47), (12, 18, 35), (18, 24, 43)):
        for _ in range(n):
            t = clock(h0, h1)
            while t in (620, 1510, 2105):
                t = clock(h0, h1)
            c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)",
                (5000 + k, "Ritz", T, t, r.choice(GUESTS), r.choice(GUESTS), r.choice(SUITES),
                 " ".join(r.choice(TEL_WORDS) for _ in range(6))))
            k += 1
    for i in range(8):
        c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)",
                  (80 + i, r.choice(["Bourse", "Gare du Nord", "Opera", "Central"]), _date(r, 5, 5), clock(8, 20),
                   r.choice(GUESTS), r.choice(GUESTS), None,
                   "PAYMENT TO %d RECEIVED STOP %s STOP" % (r.randint(10000, 99999), " ".join(r.choice(TEL_WORDS) for _ in range(3)))))
    # Ortega signs with an R too: his wire leaves the same desk at 06:20, morning by Ganimard's clock (ch7 decoy)
    c.execute("INSERT INTO telegram VALUES (7,'Ritz',?,620,'R.','Estancia Ortega, Buenos Aires',?,'SELL THE HERD STOP BUY WHEAT STOP R')",
              (T, V["ortega_suite"]))
    # --- compete ch7: the Bourse keeps its own boxes (before the bell < 10:00, the session < 15:00, the call < 17:00,
    #     after hours) and the broker's wire is in the BUSIEST: the call, 27 wires (bell 24, session 22, after hours 12).
    #     Every Bourse wire of the day is planted, so the counts are exact. He wired in three boxes, the three reading
    #     alike: before the bell (09:xx, which is the busiest of learn's boxes, the morning: 36 against the afternoon's
    #     35), the call (his), after hours (19:30, the quietest Bourse box). So learn's boxes, the quietest, his first and
    #     his last wire all land on a decoy.
    c.execute("DELETE FROM telegram WHERE office='Bourse' AND date=?", (T,))
    wire = "SHARES SOLD STOP PROCEEDS TO FOLLOW STOP %s LAST THING BEFORE DAWN AS ALWAYS STOP"   # only the drink differs
    c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)",
        (V["compete_telegram_id"], "Bourse", T, rc.randint(15, 16) * 100 + rc.randint(5, 55), "A. Brissac", "Lazard Freres, London", None,
         wire % "COGNAC"))
    brissac = {900 + rc.randint(5, 55): wire % "TEA", 1930: wire % "CONSOMME"}
    bourse = [(t, "A. Brissac") for t in brissac]
    # bands: 00-06, 06-10, 10-12, 12-15, 15-17, 17-18, 18-24 (the planted Brissac wires make 20 and 10, the answer 27)
    for h0, h1, n in ((0, 6, 4), (6, 10, 19), (10, 12, 16), (12, 15, 6), (15, 17, 26), (17, 18, 2), (18, 24, 9)):
        bourse += [(rc.randint(h0, h1 - 1) * 100 + rc.randint(0, 59), rc.choice(["J. Faure", "L. Dumesnil", "P. Lacombe"])) for _ in range(n)]
    for i, (t, who) in enumerate(bourse):
        c.execute("INSERT INTO telegram VALUES (?,?,?,?,?,?,?,?)",
                  (5200 + i, "Bourse", T, t, who, ("Lazard Freres, London", "Banque Mirabaud, Geneva", "Rothschild, Vienna")[i % 3], None,
                   brissac[t] if who == "A. Brissac" else " ".join(rc.choice(TEL_WORDS) for _ in range(5))))
    # --- ch8: room service on the 18th; Ortega's suite orders coffee first
    c.execute("DELETE FROM room_service WHERE date=? AND time<600", (T,))
    rs = [(V["lupin_suite"], 320, V["champagne"], 40), (V["lupin_suite"], 900, "coffee", 2),
          (V["ortega_suite"], 240, "coffee", 2), (V["ortega_suite"], 300, V["champagne"], 40),   # earliest champagne, not his first
          (V["neighbour_suite"], 730, V["champagne"], 40), (305, 1300, V["champagne"], 40)]
    for i, (s, t, item, amt) in enumerate(rs):
        c.execute("INSERT INTO room_service VALUES (?,?,?,?,?,?)", (1 + i, s, T, t, item, amt))
    # --- compete ch8: the broker's LAST order before dawn is the cognac (RANK by time DESC, the six o'clock filter
    #     inside the CTE). Decoys: a suite whose last order of the day is the cognac, after six; two whose FIRST order
    #     before dawn is the cognac (one the earliest cognac, one the latest). His suite orders coffee after six, so
    #     the filter outside the ranking finds nothing. All floor-2 suites with the lift rounds: ch11 is untouched.
    (his, latest, earliest, busy), late = V["compete_suites8"], others[2]   # his and three decoys: no cast stay
    t1, t2, t3 = V["compete_times8"]   # between the earliest cognac (01:00) and the latest (04:50)
    for s in (his, late, latest, earliest, busy):
        c.execute("DELETE FROM room_service WHERE suite=? AND date=?", (s, T))
    for i, (s, t, item, amt) in enumerate([(his, t1, "oysters", 18), (his, t2, "tea", 2), (his, t3, "cognac", 8), (his, 815, "coffee", 2),
                                           (late, 350, "tea", 2), (late, 730, "cognac", 8),
                                           (latest, 450, "cognac", 8), (latest, 530, "consomme", 6),
                                           (earliest, 100, "cognac", 8), (earliest, 340, "omelette", 5),
                                           (busy, 50, "consomme", 6), (busy, 140, "tea", 2), (busy, 300, "oysters", 18), (busy, 520, "coffee", 2)]):   # the most orders before dawn
        c.execute("INSERT INTO room_service VALUES (?,?,?,?,?,?)", (7 + i, s, T, t, item, amt))
    #     The broker's suite has a guest who arrived past midnight, filed under the 18th (so learn ch2's night of the
    #     17th keeps its seven), under a name of his own choosing: "Brissac" in the register would hand out the suite.
    #     The two empty cognac suites get such a guest too, so a check-in on the 18th is no tell.
    for k, (s, price) in enumerate(((his, 165), (latest, 170), (earliest, 160))):
        book(c, 47 + k, rc.choice(GUESTS), s, price, T, _add_days(T, 1))
    V["velmont_suite"] = others[1]
    conn.commit()


def plant_part2(conn, V, r):
    c = conn.cursor()
    T = V["theft_date"]
    # --- the Part II code, hidden in a noise telegram (Egg Hunter)
    c.execute("INSERT INTO telegram VALUES (9001,'Central',19120519,1512,'A. L.','To the curious clerk',NULL,?)",
              ("%s STOP THE CODE IS THE FIRST FOUR WORDS STOP" % V["part2_code"],))
    # --- ch9: Ashcombe's trunks. Seven under his household's three tickets (his own, his valet's, his maid's, each in
    #     the holder's name, so an odd person_id is no tell); one under a ticket bought for cash by an unnamed regular
    #     (so chapter 10 has to deduce Mr. Grey from the register, not read him here).
    c.execute("INSERT INTO train_ticket VALUES (1,1,19120519,'Boat Train 9:15','London')")
    c.execute("INSERT INTO person VALUES (17,'Unknown gentleman (paid cash)','English',NULL,NULL,NULL)")
    c.execute("INSERT INTO train_ticket VALUES (2,17,19120519,'Boat Train 9:15','London')")
    for pid, name, born, occ in ((23, "Bertram Hobbs", 1866, "valet"), (24, "Ada Pringle", 1884, "maid")):
        c.execute("INSERT INTO person VALUES (?,?,'English',?,?,?)", (pid, name, born, occ, r.randint(100, 1299)))
    c.execute("INSERT INTO train_ticket VALUES (3,23,19120519,'Boat Train 9:15','London')")   # his valet's
    c.execute("INSERT INTO train_ticket VALUES (4,24,19120519,'Boat Train 9:15','London')")   # his maid's
    labels = ["A-%d" % k for k in range(1, 9) if "A-%d" % k != V["trunk_no"]][:7]   # no gap in the numbering, no odd weight
    for i, trunk in enumerate(labels):   # split 3 / 3 / 1 over the three tickets: a trunk alone on its ticket is no tell
        c.execute("INSERT INTO luggage VALUES (?,?,?,'Lord Ashcombe',?)", (1 + i, (1, 1, 1, 3, 3, 3, 4)[i], trunk, r.randint(24, 38)))
    c.execute("INSERT INTO luggage VALUES (9,2,?,'Lord Ashcombe',?)", (V["trunk_no"], r.randint(24, 38)))
    # --- ch10: Blakeney and Mr. Grey alternate weeks Jan-Apr in the same suite, never overlapping.
    #     Two suspects, Almagro and Sernine, are regulars too: they stay only in Grey's weeks, plus one single
    #     night inside a Blakeney week (11 January), so they crossed him once.
    c.execute("DELETE FROM hotel_register WHERE suite=? AND checkin<19120515", (V["lupin_suite"],))
    day, rid, who = 19120106, 20000, 0
    names = ["Rupert Blakeney", "Mr. Grey"]
    grey_suites = [s for s in (216, 220, 222, 224) if s not in (V["lupin_suite"], V["neighbour_suite"], V["ortega_suite"])]
    while day < 19120501:
        out = _add_days(day, 6)
        if who == 0:   # Blakeney, always in his suite
            c.execute("INSERT INTO hotel_register VALUES (?,?,?,2,150,?,?)", (rid, "Rupert Blakeney", V["lupin_suite"], day, out))
        else:          # Grey, a different suite each time (so the suite is no shortcut); a noise guest takes 214
            s2 = grey_suites[(rid // 2) % len(grey_suites)]
            c.execute("DELETE FROM hotel_register WHERE suite=? AND checkin<? AND checkout>?", (s2, out, day))
            c.execute("INSERT INTO hotel_register VALUES (?,?,?,2,?,?,?)", (rid, "Mr. Grey", s2, r.randint(121, 145), day, out))
            rid += 1
            c.execute("INSERT INTO hotel_register VALUES (?,?,?,2,145,?,?)", (rid, r.choice(GUESTS), V["lupin_suite"], day, out))
        rid += 1; who ^= 1; day = _add_days(day, 7)
    for i, name in enumerate(["Ines de Almagro", "Paul Sernine"]):
        d = 19120113 + i     # Grey's weeks start on the 13th
        for k in range(7):
            book(c, rid, name, 301 + i, 80, d, _add_days(d, 4)); rid += 1
            d = _add_days(d, 14)
        book(c, rid, name, 301 + i, 80, 19120111, 19120112); rid += 1
    # noise guests are frequent too (few names, many stays): give every one that never met Blakeney one night that does
    ch10 = [ch for ch in plot.CHAPTERS if ch["n"] == 10][0]
    for k, (name,) in enumerate(c.execute(ch10["solution"].format(**V)).fetchall()):
        if name != V["double_alias"]:
            book(c, rid, name, 310 + k % 30, 80, 19120111, 19120112); rid += 1   # one suite each, never two guests at once
    # --- ch11: the night of the theft. Lupin's suite is silent 02:05-03:10 (lift down, lift up), then
    #     champagne at 03:20. Every other second-floor suite has a lift event
    #     inside the window, except Velmont's: he goes down at 02:30 to paint and comes back at 05:55, a longer
    #     silence than Lupin's but after the lift the porter heard.
    c.execute("DELETE FROM lift_log WHERE date=? AND time<600", (T,))
    c.execute("DELETE FROM telegram WHERE date=? AND time<600 AND suite IS NOT NULL AND id<>?", (T, V["night_telegram_id"]))
    c.execute("INSERT INTO lift_log VALUES (1,?,205,2,?,'down')", (T, V["lupin_suite"]))
    c.execute("INSERT INTO lift_log VALUES (2,?,310,2,?,'up')", (T, V["lupin_suite"]))
    lid = 10
    rounds = [s for s in FLOOR2 if s not in (V["lupin_suite"], V["velmont_suite"])]
    for t in (130, 220, 330):   # 02:20, not 02:30: no noise gap of an hour spans the lift the porter heard
        for s in rounds if t < 330 else rounds[:-1]:   # the last suite skips the 03:30 round: a second suite with two rings
            c.execute("INSERT INTO lift_log VALUES (?,?,?,2,?,?)", (lid, T, t, s, r.choice(["up", "down"]))); lid += 1
    near = rounds[:2]
    c.execute("INSERT INTO lift_log VALUES (92,?,208,2,?,'up')", (T, near[0]))
    c.execute("INSERT INTO lift_log VALUES (93,?,213,2,?,'down')", (T, near[1]))
    c.execute("INSERT INTO lift_log VALUES (90,?,230,2,?,'down')", (T, V["velmont_suite"]))
    c.execute("INSERT INTO lift_log VALUES (91,?,555,2,?,'up')", (T, V["velmont_suite"]))
    c.execute("INSERT INTO lift_log VALUES (94,?,150,2,?,'up')", (T, V["velmont_suite"]))   # home at 01:50: three rings, and no hour's gap at 02:10
    # --- ch12: the money chain, seven hops of 98%, one hop split in two, one shell with unrelated
    #     traffic the same day, crossing into June. The last account belongs to the Comtesse (person 9).
    amt, acct, chain, day = V["chain_amount"], V["shell_account"], [], 19120520
    hops = r.sample(range(60000, 69999), 7)
    for h, nxt in enumerate(hops):
        c.execute("INSERT INTO bank_account VALUES (?,?,?)", (nxt, 9 if h == 6 else None, r.choice(["Societe Generale", "Banque de Paris", "Comptoir National"])))
        amt = round(amt * 0.98)
        if h == 3:   # split hop
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (90000 + h, acct, nxt, day, amt // 2))
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (90100 + h, acct, nxt, day, amt - amt // 2))
        else:
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (90000 + h, acct, nxt, day, amt))
        if h == 4:   # unrelated money in and out of the same shell account, same day
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'deposit')", (90200, r.randint(100, 4000), nxt, day, 900))
            c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (90201, nxt, r.randint(100, 4000), day, 850))
        chain.append((nxt, amt)); acct = nxt; day = _add_days(day, 3)   # 20 May + 3*6 = 7 June
    V["chain"] = chain
    assert chain[-1][1] == V["chain_last"]
    owned = [i for (i,) in c.execute("SELECT id FROM bank_account WHERE person_id IS NOT NULL AND id < 4100 AND id NOT IN (?,?)",
                                     (V["fence_account"], V["compete_fence_account"]))]
    for i in range(12):   # other people move large sums too, every other day from 21 May to 13 June: amount or date alone follows nothing
        c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')",
                  (90300 + i, r.choice(owned), r.choice(owned), _add_days(19120521, 2 * i), r.randint(20000, 40000)))
    # the last hop's amount (forty thousand less 2 per cent seven times) and one franc more move between strangers in
    # early June, so one multiplication and a WHERE amount = ... finds no single owner (review R2-12)
    last = chain[-1][1]
    for k, a in enumerate((last, last + 1)):
        c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (90320 + k, r.choice(owned), r.choice(owned), _add_days(19120601, 3 * k), a))
    # every suspect banks too, and three of them are paid 30-40 kF in the same weeks: an owner who is a story name
    # proves nothing (review R2-13). Ortega sells cattle, Velmont is paid a portrait, Almagro sells a necklace.
    for k, pid in enumerate((1, 2, 3, 4, 5, 6, 10)):
        c.execute("INSERT INTO bank_account VALUES (?,?,?)", (4200 + k, pid, r.choice(["Credit Lyonnais", "Societe Generale", "Banque de Paris", "Comptoir National"])))
    for k, (pid, d, a) in enumerate(((4, 19120524, 36500), (3, 19120529, 31000), (5, 19120611, 38200))):
        c.execute("INSERT INTO bank_transaction VALUES (?,?,?,?,?,'transfer')", (90330 + k, r.choice(owned), 4200 + (1, 2, 3, 4, 5, 6, 10).index(pid), d, a))
    conn.commit()


def scatter_planted(conn, noise, r, keep):
    """Planted rows go in with ids outside the noise range (below 100, or blocks above it), so SELECT * without WHERE,
    MAX(id) or an id range would list the plot. Swap each one with a random noise row from the middle of its table;
    foreign keys follow the swap. Only the ids pinned in V (`keep`, per table, drawn inside the noise range) and the
    Part II code wire stay put, and nothing may name a planted row by a literal id outside plant_part1 / plant_part2."""
    tables = [t for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    refs = fk_refs(conn)
    planted = {}   # each table's planted ids once swapped (link_tables keeps the hotel guests off them)
    conn.commit()
    conn.execute("PRAGMA foreign_keys = OFF")   # the swap moves parent and children in three steps
    for t in tables:
        ids = {i for (i,) in conn.execute("SELECT id FROM %s" % t)}
        pool = sorted(ids & noise[t])
        pool = pool[len(pool) // 4: 3 * len(pool) // 4]
        planted[t] = ids & keep.get(t, set())
        for a in sorted(ids - noise[t] - keep.get(t, set())):
            b = pool.pop(r.randrange(len(pool)))
            swap_ids(conn, t, a, b, refs)
            planted[t].add(b)
    conn.commit()
    conn.execute("PRAGMA foreign_keys = ON")
    assert not conn.execute("PRAGMA foreign_key_check").fetchall(), "scatter_planted broke a foreign key"
    return planted


def fk_refs(conn):
    """{parent table: [(child table, column)]} from the declared foreign keys."""
    tables = [t for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    refs = {t: [] for t in tables}
    for t in tables:
        for fk in conn.execute("PRAGMA foreign_key_list(%s)" % t):
            refs[fk[2]].append((t, fk[3]))
    return refs


def swap_ids(conn, t, a, b, refs):
    """Rows a and b of t trade ids, every foreign key following its row (call with foreign_keys OFF)."""
    for x, y in ((a, -1), (b, a), (-1, b)):
        conn.execute("UPDATE %s SET id=? WHERE id=?" % t, (y, x))
        for rt, col in refs[t]:
            conn.execute("UPDATE %s SET %s=? WHERE %s=?" % (rt, col, col), (y, x))


GUEST_DRINKS = ["absinthe, louched", "tea with three lumps", "hot chocolate", "Vichy water", "a Kir", "lemonade on ice",
                "green Chartreuse", "Calvados", "Byrrh", "cafe au lait", "any Bordeaux", "beer from Strasbourg", "barley water"]
GUEST_PETS = ["a parrot that swears in Latin", "a tortoise named Achille", "a greyhound afraid of pigeons", "two Siamese cats",
              "a goldfish in a travelling bowl", "none, but asks after yours", "a ferret, undeclared", "a canary that sings Offenbach",
              "a dachshund in a knitted jumper", "a hedgehog, for the garden", None]
GUEST_HABITS = ["counts the stairs out loud", "sleeps with the window open in January", "complains about the soup, then orders more",
                "writes to the newspapers", "whistles in the corridors", "reads the menu like a novel", "rearranges the furniture",
                "asks the time and argues with the answer", "keeps a diary in code", "brings his own teaspoon", "naps in the reading room"]
GUEST_REMARKS = ["Always settles. Eventually.", "Charming. Sings in the bath.", "Do not seat near the Baroness.",
                 "Tips the cat, not the staff.", "Has asked for the moon. Twice.", "No complaints. Suspicious.",
                 "Prefers the garden side.", "Never before noon.", "A delight, by all accounts but his own.", None]


def link_tables(conn, V, r, planted):
    """The links between tables, added once every row is planted and the ids are final (after scatter_planted).
    Each is read from the data itself, so no puzzle changes: an interview's speaker, a cab's dropoff address, and a
    guest card (1:1 with a person; fun only, never a clue, and none for the cast)."""
    c = conn.cursor()
    # the hotel guests who talk to the police join the census: appended above the noise, then each trades ids with a
    # random noise person, so interview.person_id spreads over the census like the cast's ids do. Left at the top, the
    # cast would be the only speakers whose person_id another table's id can meet (a meaningless
    # police_report.id = interview.person_id join listed only the planted interviews).
    guest_id = {name: 6000 + i for i, name in enumerate(GUESTS)}
    homes = [a for (a,) in c.execute(   # any address but the two boarding houses, whose tenants ch5 counts (5)
        "SELECT id FROM address WHERE NOT (number=? AND street=?) AND NOT (number=? AND street=?) ORDER BY id",
        (V["fence_number"], V["fence_street"], V["compete_fence_number"], V["compete_fence_street"])).fetchall()]
    c.executemany("INSERT INTO person VALUES (?,?,?,?,?,?)",
        [(guest_id[n], n, r.choice(NATION), r.randint(1840, 1894), r.choice(OCCUP), r.choice(homes)) for n in GUESTS])
    noise_people = sorted(i for (i,) in c.execute("SELECT id FROM person WHERE id BETWEEN 100 AND 5099") if i not in planted)
    refs = fk_refs(conn)
    conn.commit()
    conn.execute("PRAGMA foreign_keys = OFF")
    for n, b in zip(GUESTS, r.sample(noise_people, len(GUESTS))):
        swap_ids(conn, "person", guest_id[n], b, refs)
        guest_id[n] = b
    conn.commit()
    conn.execute("PRAGMA foreign_keys = ON")
    c.execute("ALTER TABLE interview ADD COLUMN person_id INTEGER REFERENCES person(id)")
    for (iid, name) in c.execute("SELECT id, person_name FROM interview").fetchall():
        pid = guest_id.get(name) or c.execute("SELECT MIN(id) FROM person WHERE name=?", (name,)).fetchone()[0]
        c.execute("UPDATE interview SET person_id=? WHERE id=?", (pid, iid))   # unnamed witnesses stay NULL
    # every street dropoff points to an address row (created when the cab book names one the census does not have)
    c.execute("ALTER TABLE cab_ride ADD COLUMN dropoff_address_id INTEGER REFERENCES address(id)")
    known = {}
    for (aid, num, street) in c.execute("SELECT id, number, street FROM address ORDER BY id").fetchall():
        known.setdefault("%d %s" % (num, street), aid)
    nxt = c.execute("SELECT MAX(id) FROM address").fetchone()[0] + 1
    for (drop,) in c.execute("SELECT DISTINCT dropoff FROM cab_ride").fetchall():
        num, _, street = drop.partition(" ")
        if not num.isdigit():
            continue   # a station or a square: no address
        if drop not in known:
            c.execute("INSERT INTO address VALUES (?,?,?,?)", (nxt, int(num), street, r.randint(1, 20)))
            known[drop] = nxt; nxt += 1
        c.execute("UPDATE cab_ride SET dropoff_address_id=? WHERE dropoff=?", (known[drop], drop))
    # guest cards: one per hotel guest, 1:1 with the person (UNIQUE), fun only
    c.execute("CREATE TABLE guest_card (id INTEGER PRIMARY KEY, person_id INTEGER UNIQUE REFERENCES person(id), "
              "favourite_drink TEXT, pet TEXT, habit TEXT, desk_remark TEXT)")
    c.executemany("INSERT INTO guest_card VALUES (?,?,?,?,?,?)",
        [(100 + i, guest_id[n], r.choice(GUEST_DRINKS), r.choice(GUEST_PETS), r.choice(GUEST_HABITS), r.choice(GUEST_REMARKS))
         for i, n in enumerate(GUESTS)])
    conn.commit()


def clock_times(conn):
    """Planting works on HHMM integers (205 = 02:05); students read 'HH:MM' text, which still sorts and compares."""
    for (t, ddl) in conn.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND sql LIKE '% time INTEGER%'").fetchall():
        cols = [c[1] for c in conn.execute("PRAGMA table_info(%s)" % t)]
        conn.execute("ALTER TABLE %s RENAME TO %s_old" % (t, t))
        conn.execute(ddl.replace(" time INTEGER", " time TEXT"))
        conn.execute("INSERT INTO %s SELECT %s FROM %s_old" % (t, ", ".join(
            "printf('%02d:%02d', time / 100, time % 100)" if c == "time" else c for c in cols), t))
        conn.execute("DROP TABLE %s_old" % t)
    conn.commit()   # an open transaction would leave write_outputs' backup retrying forever


def build_db(seed):
    V = plant_values(seed)
    r = random.Random(seed)
    conn = empty_db()
    fill_noise(conn, V, r)
    noise = {t: {i for (i,) in conn.execute("SELECT id FROM %s" % t)}
             for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    plant_part1(conn, V, r)
    plant_part2(conn, V, r)
    planted = scatter_planted(conn, noise, r, keep={"police_report": {V["report_id"], V["compete_report_id"]}, "bank_account": set(V["accounts"]),
                                          "telegram": {V["night_telegram_id"], V["compete_telegram_id"], 9001}})
    link_tables(conn, V, r, planted["person"])
    clock_times(conn)
    # The ch.1 decoy (the eve's Ritz theft): a wrong answer the site's "Filed Under the 17th" badge recognises,
    # looked up after scatter_planted moved it. Shipped in chapters.json, so it must never be the answer.
    (V["decoy_report_id"],) = conn.execute(
        "SELECT id FROM police_report WHERE description LIKE 'A bottle of Pommery 1906%'").fetchone()
    assert V["decoy_report_id"] not in (V["report_id"], V["compete_report_id"])
    return conn, V


def check_discovery(conn, V, ch, compete=False):
    """Each chapter's discovery queries must actually surface the fact the story withholds."""
    for d in ch.get("discovery_compete" if compete else "discovery", []):
        rows = conn.execute(sqlite_sql(d["query"].format(**V))).fetchall()
        if "row_count" in d:
            assert len(rows) == d["row_count"], \
                "chapter %s discovery: got %d rows, expected %d (%s)" % (ch["n"], len(rows), d["row_count"], d["query"])
        needles = d.get("must_contain", [])   # one string, or several facts the same query must show
        for needle in [needles] if isinstance(needles, str) else needles:
            needle = needle.format(**V)   # case-insensitive: telegrams are upper-cased
            assert needle.lower() in str(rows).lower(), \
                "chapter %s discovery: %r not found in %r (%s)" % (ch["n"], needle, rows, d["query"])
            for k in ["story", "objective", "answer_form"]:   # the chapter's own text must not hand it back
                text = ch.get(k + ("_compete" if compete else ""), ch.get(k, "")).format(**V)
                assert needle.lower() not in text.lower(), "chapter %s %s gives away %r" % (ch["n"], k, needle)


def questions(ch):
    """A chapter's questions in play order, as (step, question): chapter I's step 1 (learn only, the date; plot's
    `step1` with the chapter's story) as step 1, then the chapter itself as step 0. Each checks like a chapter."""
    if "step1" in ch:
        yield 1, {**ch["step1"], "story": ch["story"]}
    yield 0, ch


def check_chapter(conn, V, ch, compete=False):
    """The solution returns exactly the answer; the naive query does not (wrong count, or a wrong value)."""
    check_discovery(conn, V, ch, compete)
    suf = "_compete" if compete else ""
    want = normalise(str(V[ch["answer_key" + suf]]))
    # a result whose first column holds only the answer gives it away on any number of rows (the student reads one value)
    gives = lambda rows: bool(rows) and {normalise(str(r[0])) for r in rows} == {want}
    rows = conn.execute(sqlite_sql(ch["solution" + suf].format(**V))).fetchall()
    assert len(rows) == 1 and normalise(str(rows[0][0])) == want, \
        "chapter %d%s: solution returned %r" % (ch["n"], suf, rows[:3])
    for trap in [v for t in ch.get("traps" + suf, []) for v in like_variants(t.format(**V))]:   # other plausible shortcuts that must not reach the answer
        rows = conn.execute(sqlite_sql(trap)).fetchall()
        assert not gives(rows), "chapter %d%s: trap %r does not bite" % (ch["n"], suf, trap)
    rows = conn.execute(sqlite_sql(ch["naive" + suf].format(**V))).fetchall()
    naive_rows = ch["naive_rows" + suf]
    assert naive_rows is None or len(rows) == naive_rows, \
        "chapter %d%s: naive returned %d rows, expected %d" % (ch["n"], suf, len(rows), naive_rows)
    assert not gives(rows), "chapter %d%s: trap does not bite" % (ch["n"], suf)
    return len(rows)


def like_variants(sql):
    """A LIKE trap also as ILIKE: the terminal offers both, so neither may reach the answer."""
    return [sql] + [re.sub(r"\bLIKE\b", "ILIKE", sql)] * bool(re.search(r"\bLIKE\b", sql))


def plot_queries():
    """Every plot query (learn and the compete seasons) and the schema, as JSON for test_site.mjs's strict-terminal test."""
    out = []
    for seed in [1912] + list(range(1, SEASONS + 1)):
        V = plant_values(seed)
        for step, ch in [q for c in plot.CHAPTERS for q in questions(c)]:
            n = "%dstep" % ch["n"] if step else ch["n"]
            for k in ["solution", "naive", "solution_compete", "naive_compete"]:
                if k in ch:
                    out.append(["%d ch%s %s" % (seed, n, k), ch[k].format(**V)])
            for k in ["traps", "traps_compete"]:
                out += [["%d ch%s %s" % (seed, n, k), v] for t in ch.get(k, []) for v in like_variants(t.format(**V))]
            for k in ["discovery", "discovery_compete"]:
                out += [["%d ch%s %s" % (seed, n, k), d["query"].format(**V)] for d in ch.get(k, [])]
    conn = sqlite3.connect("site/mystery.sqlite")   # the schema the browser reads (link_tables' columns too); the seasons share it
    schema = {t: [[c[1], c[2], c[5]] for c in conn.execute("PRAGMA table_info(%s)" % t)]
              for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    return {"schema": schema, "queries": out}


def sha(s):
    return hashlib.sha256(normalise(str(s)).encode()).hexdigest()


# Whether a chapter's answer is a person's name, read from the English answer_form (plot.py) whatever the language:
# a translated form ("le nom...") must never drop the surname-alone spelling.
EN_NAME = {(c["n"], suf): "name" in c["answer_form" + suf] for c in plot.CHAPTERS for suf in ["", "_compete"] if "answer_form" + suf in c}


def is_name(ch, suf=""):
    return EN_NAME[(ch["n"], suf)]


def hashes(answer, name):
    """The accepted spellings: the normalised answer, plus the surname alone when the answer is a person's name."""
    return [sha(f) for f in answer_forms(answer, name)]


# shipped in chapters.json for the page's ?selftest: uses no planted value
FIXTURE = [("  Phileas Fogg, Esq. ", "phileas fogg"), ("phileas   fogg", "phileas fogg"),
           ("Lord Eddard Stark", "eddard stark"), ("STARK", "stark"), ("75-9999", "759999"), ("75 9999", "759999"),
           ("12 rue de la Paix", "12 paix"), ("Suite 305", "305"), ("room 305", "305"), ("0305", "305"),
           ("Mr. Waldo", "waldo"), ("M. Dupont", "dupont"), ("Countess Smith", "smith"), ("Comtesse de Segur", "segur"),
           ("Trunk no B-3", "b3"), ("B 3", "b3"), ("B3", "b3"), ("WIRE 12 STOP", "12"),
           ("stop at the door stop", "stop at door"), ("STOP", "stop"),
           ("Se\u00f1ora Ib\u00e1\u00f1ez", "ibanez"), ("Ch\u00e2teau d'If", "chateau d if"), ("\u0152uvre n\u00b0 5", "oeuvre 5"),
           ("le rapport 12", "12"), ("la habitaci\u00f3n 305", "305"),
           ("compte n\u00b0 12", "12"), ("informe n.\u00ba 12", "12"), ("N\u00ba 12", "12"), ("n\u00fam. 12", "12"),
           ("account number 12", "12"), ("Nr. 12", "12"), ("trunk number B-3", "b3")]

# "How it's done" (learn only): each chapter's walkthrough ships encrypted under its own answer, stdlib on this side,
# WebCrypto in site/howto.js. Per accepted form i (hashes' order): K_i = PBKDF2-HMAC-SHA256(form, salt_i, HOWTO_ITER);
# the content key CK = HMAC(K_0, "content") is wrapped as CK xor HMAC(K_i, "wrap") + HMAC(K_i, "wrap-mac")[:16];
# the payload is XORed with HMAC(HMAC(CK, "enc"), counter) blocks and tagged with HMAC(HMAC(CK, "mac"), ct).
# Salts come from a Random seeded by seed and chapter, so a rebuild without changes leaves chapters.json alone.
HOWTO_ITER = 200000


def _hm(key, msg):
    return hmac.new(key, msg.encode() if isinstance(msg, str) else msg, hashlib.sha256).digest()


def _stream(ck, data):
    enc = _hm(ck, "enc")
    ks = b"".join(_hm(enc, i.to_bytes(4, "big")) for i in range((len(data) + 31) // 32))
    return bytes(a ^ b for a, b in zip(data, ks))


@functools.lru_cache(maxsize=None)
def _pbkdf2(form, salt):
    return hashlib.pbkdf2_hmac("sha256", form.encode(), salt, HOWTO_ITER, 32)


def howto_box(payload, forms, seed, n, lang="en"):
    """payload (JSON-able) encrypted for every accepted normalised form; base64 fields for chapters.json. The language
    is in the salt (English unchanged), so two languages' walkthroughs never share a keystream."""
    r = random.Random("howto|%d|%d" % (seed, n) + ("" if lang == "en" else "|" + lang))
    salts = [bytes(r.getrandbits(8) for _ in range(16)) for _ in forms]
    keys = [_pbkdf2(f, s) for f, s in zip(forms, salts)]
    ck = _hm(keys[0], "content")
    wraps = []
    for k in keys:
        w = bytes(a ^ b for a, b in zip(ck, _hm(k, "wrap")))
        wraps.append(w + _hm(_hm(k, "wrap-mac"), w)[:16])
    ct = _stream(ck, json.dumps(payload, ensure_ascii=lang == "en").encode())
    b64 = lambda b: base64.b64encode(b).decode()
    return {"iter": HOWTO_ITER, "salts": [b64(s) for s in salts], "wraps": [b64(w) for w in wraps],
            "ct": b64(ct), "tag": b64(_hm(_hm(ck, "mac"), ct))}


def howto_open(box, form, i):
    """The decryption, as site/howto.js does it (tests); None when the form or the box is wrong."""
    d = lambda s: base64.b64decode(s)
    k = hashlib.pbkdf2_hmac("sha256", form.encode(), d(box["salts"][i]), box["iter"], 32)
    w = d(box["wraps"][i])
    if not hmac.compare_digest(w[32:], _hm(_hm(k, "wrap-mac"), w[:32])[:16]):
        return None
    ck = bytes(a ^ b for a, b in zip(w[:32], _hm(k, "wrap")))
    ct = d(box["ct"])
    if not hmac.compare_digest(d(box["tag"]), _hm(_hm(ck, "mac"), ct)):
        return None
    return json.loads(_stream(ck, ct))


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]


MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
MOIS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre", "novembre", "decembre"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def date_forms(d):
    """The normalised spellings a date answer accepts (chapter I's step 1): 1912-05-18, 18/05/1912, 05/18/1912, 18/5,
    18/05/12, 18 May 1912, May 18th, the 18th, 18, le 18, el dia 18, the night of the 18th, Saturday the 18th of May 1912,
    samedi 18 mai, la nuit du 18, la madrugada del 18, sabado 18 de mayo de 1912..., with or without the weekday, the month or the year. English, French and Spanish
    (every page accepts any language's date, owner 2026-12-04; normalise folds the accents). Each is written as a
    player would and goes through normalise."""
    y, m, day = d // 10000, d // 100 % 100, d % 100
    wd = datetime.date(y, m, day).weekday()
    nth = "%d%s" % (day, "th" if 10 <= day <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th"))
    raw = {"%d%02d%02d" % (y, m, day)}
    for a, b in [(day, m), (m, day)]:
        for f in ["%d/%d", "%02d/%02d"]:
            raw |= {f % (a, b), f % (a, b) + "/%d" % y, f % (a, b) + "/%02d" % (y % 100)}
    raw |= {"%d-%d-%d" % (y, m, day), "%d-%02d-%02d" % (y, m, day)}
    for w in ["", WEEKDAYS[wd], JOURS[wd], DIAS[wd]]:
        for night in ["", "the night of", "la nuit du", "la noche del", "la madrugada del"]:
            raw.add(" ".join(x for x in [night, w, "the", nth] if x))
            # the bare day: "18", "le 18", "samedi 18", "la nuit du 18", "el dia 18", "la noche del 18"
            raw.add(" ".join(x for x in [night, w, str(day)] if x))
            raw.add(" ".join(x for x in [night, w, "dia", str(day)] if x))
            for dd in [str(day), nth]:
                for mo in [MONTHS[m - 1], MOIS[m - 1], MESES[m - 1]]:
                    for shape in ["{d} {m}", "{d} of {m}", "{m} {d}", "{d} de {m}"]:
                        for yr in ["", " %d" % y, " de %d" % y]:
                            raw.add(" ".join(x for x in [night, w, shape.format(d=dd, m=mo) + yr] if x))
    return sorted({normalise(f) for f in raw})


def answer_forms(answer, name):
    """The normalised spellings hashes() accepts, in the same order (name: is_name of the chapter)."""
    n = normalise(str(answer))
    return [n] + [n.split()[-1]] * (name and " " in n)


def date_short(d):
    """A date's commonest spellings, normalised, for a miss (plot.MISSES `date=True`): date_forms gives 791 a date,
    too many to ship for a reply. The number, ISO, d/m, d/m/y, the bare day, the Nth, and day with month in English,
    French and Spanish, with or without the year."""
    y, m, day = d // 10000, d // 100 % 100, d % 100
    nth = "%d%s" % (day, "th" if 10 <= day <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th"))
    raw = {str(d), "%d-%02d-%02d" % (y, m, day), "%d/%d" % (day, m), "%02d/%02d" % (day, m), "%02d/%02d/%d" % (day, m, y),
           "%d/%d/%d" % (day, m, y), str(day), "the " + nth, "le %d" % day, "el %d" % day}
    for mo in [MONTHS[m - 1], MOIS[m - 1], MESES[m - 1]]:
        for f in ["%s %s" % (day, mo), "%s %s" % (nth, mo), "%s of %s" % (nth, mo), "%s %s" % (mo, day), "%s %s" % (mo, nth), "%s de %s" % (day, mo)]:
            raw |= {f, "%s %d" % (f, y), "%s de %d" % (f, y)}
    return sorted({normalise(f) for f in raw})


MISS_MAX = 12   # values a miss may match: a reply for half a table is noise, and an aid to elimination


def shape(V, ch):
    """What the answer looks like, for the page's generic reply to a number where a name is asked (or the reverse):
    "name", "number" (written in digits only: ids, accounts, suites; never a plate or a trunk) or "other"."""
    return "name" if is_name(ch) else "number" if str(V[ch["answer_key"]]).isdigit() else "other"


def miss_hashes(conn, V, q, accepted, name=False):
    """A question's replies to likely wrong answers (plot.MISSES; q a chapter or its step 1, accepted its normalised
    answers): {"replies": [...], "ids": [...], "sha256": {hash: index}}, hashes only. A value belongs to the first miss
    that yields it; a miss that matches nothing (its decoy left the data), more than MISS_MAX values or nothing but
    accepted answers fails the build like a trap that stops biting."""
    out, taken = {"replies": [], "ids": [], "sha256": {}}, set(accepted)
    for i, m in enumerate(q["misses"]):
        where = "chapter %s miss %s" % (q["n"], m["id"])
        assert ("query" in m) != ("values" in m) and "LIMIT" not in m.get("query", "").upper(), where + ": one of query or values, never LIMIT"
        vals = [r[0] for r in conn.execute(sqlite_sql(m["query"].format(**V)))] if "query" in m else [v.format(**V) for v in m["values"]]
        assert len(set(vals)) <= MISS_MAX, "%s matches %d values" % (where, len(set(vals)))
        forms = {f for v in vals for f in (date_short(int(v)) if m.get("date") else answer_forms(v, name))}
        assert all(forms), where + ": an empty value"
        forms -= taken
        assert forms, where + " matches nothing of its own"
        taken |= forms
        out["replies"].append(m["reply"])
        out["ids"].append(m["id"])
        out["sha256"].update((hashlib.sha256(f.encode()).hexdigest(), i) for f in sorted(forms))
    return out


def howto_payload(V, ch):
    """The walkthrough's steps and the reference SQL, as solution.sql prints them."""
    sql = [[d.get("note", "").format(**V), format_sql(d["query"].format(**V) + ";")] for d in ch.get("discovery", [])]
    sql.append([ch.get("explain", "").format(**V), format_sql(ch["solution"].format(**V) + ";")])
    return {"steps": ch["howto"], "sql": sql}


def chapters_json(V, mode="learn", P=None, code=None, conn=None):
    """P: plot.localised(lang, ...) for a language build (learn only), None for the English. code: that language's
    Part II code (its 9001 wire), accepted beside the English one. conn: the built database, for the learn replies to
    likely wrong answers (`misses`, `shape`); without it the file has neither."""
    P = P or plot.localised()
    lang, chapters = P.lang, []
    src = P.CHAPTERS if mode == "learn" else P.CHAPTERS[:8]
    suf = "" if mode == "learn" else "_compete"
    for ch in src:
        d = {"title": ch.get("title" + suf, ch["title"]).format(**V), "story": ch.get("story" + suf, ch["story"]).format(**V)}   # compete: its own Part I stories
        d["objective"] = ch["objective" + suf].format(**V)
        d["answer_form"] = ch["answer_form" + suf].format(**V)
        d["telegram"] = ch.get("telegram" + suf, ch["telegram"]).format(**V)
        d["board"] = ch.get("board" + suf, ch["board"])   # what the answer is, on its case-board card
        d.update(n=ch["n"], tables=ch["tables"], construct=ch.get("construct" + suf, ch["construct"]))
        d["answer_sha256"] = hashes(V[ch["answer_key" + suf]], is_name(ch, suf))   # checked in the browser
        if mode == "learn":
            d["where"] = ch["where"]   # the Hint's "Where to look" line, learn only
            for step, st in questions(ch):
                if step:   # step 1 (the date): its own objective, board label and accepted spellings
                    d["step1"] = dict(objective=st["objective"], answer_form=st["answer_form"], board=st["board"], where=st["where"],
                                      answer_sha256=[sha(f) for f in date_forms(V[st["answer_key"]])],
                                      eve_sha256=sorted(sha(f) for f in set(date_forms(V["eve_date"]) + [normalise(w) for w in st["wrong"]])))   # the eve's spellings, hashed: its own reply and the "Filed Under the 17th" badge
                if conn:
                    forms = date_forms(V[st["answer_key"]]) if step else answer_forms(V[ch["answer_key"]], is_name(ch))
                    if step:   # the eve has its own reply; the report typed early too
                        forms = forms + date_forms(V["eve_date"]) + [normalise(w) for w in st["wrong"]] + answer_forms(V[ch["answer_key"]], False)
                    (d["step1"] if step else d)["misses"] = miss_hashes(conn, V, st, forms, not step and is_name(ch))
            if conn:
                d["shape"] = shape(V, ch)
            d["howto"] = howto_box(howto_payload(V, ch), answer_forms(V[ch["answer_key"]], is_name(ch)), V["seed"], ch["n"], lang)
        chapters.append(d)
    out = dict(mode=mode, normalise_fixture=FIXTURE,
               cast=P.CAST, wrong_suspects=P.WRONG_SUSPECTS, wrong_default=P.WRONG_DEFAULT,
               chapters=chapters, decoys={"1": V["decoy_report_id"]} if mode == "learn" else {})
    if mode == "learn":
        out["endings"] = {k: v.format(**V) for k, v in P.ENDINGS.items()}
        codes = [V["part2_code"]] + [code] * bool(code and code != V["part2_code"])   # every page accepts the English code
        out["part2_code_sha256"] = [sha(f) for c in codes for f in [c, c.split(" ", 1)[1]]]   # with or without its STOP
    if lang != "en":
        out["lang"] = lang
        out["films_dir"] = "video/" if os.path.isdir(os.path.join("site", lang, "video")) else "../video/"
    return out


# A port of site/terminal.js formatSql (Ctrl+F in the terminal), so solution.sql reads like a formatted query.
# The site test runs the JS formatter over solution.sql and requires it to change nothing: the two must agree.
SQL_KEYWORDS = set(("select from where and or not in is null like ilike glob between join inner left right full outer "
    "cross natural on using as group by order having limit offset distinct all union intersect except with recursive case "
    "when then else end asc desc over partition rows range exists cast collate escape values insert into update set delete "
    "create table view drop filter window").split(" "))
SQL_FUNCS = set("count sum avg min max abs round length lower upper substr trim replace coalesce ifnull nullif date time "
    "strftime rank dense_rank row_number lag lead ntile first_value last_value printf cast".split(" "))
JOIN_LEAD = {"left", "right", "inner", "full", "cross", "natural", "outer"}
CLAUSES = {"from", "where", "group", "having", "order", "limit", "union", "intersect", "except", "window"}
SQL_TOKEN = re.compile(r"""(\s+)|(--[^\n]*)|(/\*[\s\S]*?(?:\*/|$))|('(?:[^']|'')*'?|"(?:[^"]|"")*"?)|([^\W\d]\w*)|([\s\S])""")


def format_sql(src):
    parens, out, space, prev, start, between = [], "", False, "", True, False

    def br(extra):
        nonlocal out, space
        out = out.rstrip() + "\n" + "  " * (sum(parens) + extra)
        space = False

    for m in SQL_TOKEN.finditer(src):
        t, ws, line, block, string, word = m.group(0), m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        if ws:
            space = out != ""
            continue
        w = word.lower() if word else ""
        rest = src[m.end():]
        if word and (not parens or parens[-1]) and not start:
            if w in CLAUSES or (w == "select" and prev != "(") or ((w in JOIN_LEAD or w == "join") and prev not in JOIN_LEAD):
                br(0)
            elif w in ("and", "or") and not between:
                br(1)
        if w == "and" and between:
            between = False
        if w == "between":
            between = True
        text = word.upper() if word and (w in SQL_KEYWORDS or (w in SQL_FUNCS and re.match(r"\s*\(", rest))) else t
        if t == ")" and parens and parens.pop():
            br(0)
        if space and out and not out[-1].isspace():
            out += " "
        out += text
        space = False
        if t == "(":
            parens.append(bool(re.match(r"\s*(select|with)\b", rest, re.I)))
            if parens[-1]:
                br(0)
        if line:
            br(0)
        if t == ";":
            out += "\n"
            start, prev, parens = True, "", []
            continue
        if not string and not line and not block:
            prev = w or t
        start = False
    return re.sub(r"[ \t]+$", "", out, flags=re.M).strip()


def solution_sql(V):
    out = ["-- The Ritz Affair: reference path (seed %d). Each chapter first finds the facts the story withholds, then answers." % V["seed"]]
    # the answer key first, in the order a player needs it (the Part II code between chapters 8 and 9)
    key = ["-- Answers, in play order:"]
    for ch in plot.CHAPTERS:
        for step, q in questions(ch):   # chapter I's first question, then each chapter's
            key.append("--       %-30s %s" % ("Step 1: " + q["board"].lower(), V[q["answer_key"]]) if step else
                       "--   %2d. %-30s %s" % (q["n"], q["title"].format(**V), V[q["answer_key"]]))
        if ch["n"] == 8:
            key.append("--       %-30s %s" % ("Part II code (telegram)", V["part2_code"]))
    out.append("\n".join(key))
    for ch in plot.CHAPTERS:
        lines = ["-- %02d. %s (%s) -> %s: %s" % (ch["n"], ch["title"].format(**V), ch["construct"],
                 ch["answer_form"].format(**V), V[ch["answer_key"]])]
        for d in ch.get("discovery", []):
            if "note" in d:
                lines.append("-- " + d["note"].format(**V))
            lines.append(format_sql(d["query"].format(**V) + ";"))
        for step, st in questions(ch):
            if step:
                lines += ["-- Step 1, %s (any spelling of that day: 1912-05-18, 18 May 1912...):" % st["answer_form"],
                          format_sql(st["solution"].format(**V) + ";"), "-- Step 1 answer: %s" % V[st["answer_key"]], "-- Step 2:"]
        if "explain" in ch:
            lines.append("-- " + ch["explain"].format(**V))
        lines.append("-- The answer:")
        lines.append(format_sql(ch["solution"].format(**V) + ";"))
        lines.append("-- Answer: %s" % V[ch["answer_key"]])
        out.append("\n".join(lines))
        if ch["n"] == 8:   # between the parts: the telegram whose code, typed in the answer box, opens Part II
            out.append("\n".join([
                "-- Part II: the code. Lupin mentioned a Chapter IX; a telegram is addressed to a curious clerk.",
                format_sql("SELECT * FROM telegram WHERE recipient LIKE '%curious clerk%';"),
                "-- Type the first four words of its text in the answer box.",
                "-- Answer: %s" % V["part2_code"]]))
    return "\n\n".join(out) + "\n"


def write_outputs(conn, V, site_dir="site", mode="learn"):
    stem = "mystery" if mode == "learn" else "season-%d" % V["seed"]
    path = os.path.join(site_dir, stem + ".sqlite")
    if os.path.exists(path):
        os.remove(path)
    disk = sqlite3.connect(path)
    conn.backup(disk)
    disk.close()
    with open(os.path.join(site_dir, ("chapters" if mode == "learn" else stem) + ".json"), "w") as f:
        json.dump(chapters_json(V, mode, conn=conn), f, indent=1, ensure_ascii=True)
    if mode == "learn":
        with open("solution.sql", "w") as f:
            f.write(solution_sql(V))
        with open(os.path.join(site_dir, "schema.svg"), "w") as f:
            f.write(erd.svg(conn, chapters=[ch["tables"] for ch in plot.CHAPTERS]))
        bakery.write(os.path.join(site_dir, "learn"))      # the handbook's database script and counts (self-checked)
        erd.write_bakery(os.path.join(site_dir, "learn"))   # the handbook's own schema, inlined in its pages


def text_cells(conn):
    """Every text cell of the database as (table, column, value)."""
    for t in [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]:
        cols = [c[1] for c in conn.execute("PRAGMA table_info(%s)" % t)]
        for row in conn.execute("SELECT * FROM %s" % t):
            for c, v in zip(cols, row):
                if isinstance(v, str):
                    yield t, c, v


CURLY = "\u2018\u2019\u201c\u201d"


def check_data(conn, lang="en"):
    """The data any language ships: English pure ASCII; every language NFC, no non-breaking space, no curly quote
    (students type straight ones), telegrams upper-case ASCII (1912 cable, as the English)."""
    for t, c, v in text_cells(conn):
        if lang == "en":
            v.encode("ascii")
        assert unicodedata.is_normalized("NFC", v), "%s.%s not NFC: %r" % (t, c, v)
        assert "\u00a0" not in v and not set(CURLY) & set(v), "%s.%s holds a non-breaking space or a curly quote: %r" % (t, c, v)
        if t == "telegram" and c == "text":
            assert v == v.upper() and v.isascii(), "telegram not upper-case ASCII: %r" % v


def check_like_traps(conn, V, P):
    """A LIKE trap that matches nothing guards nothing (a translated clue word that missed the data): every LIKE trap,
    and its ILIKE twin, returns rows."""
    for step, ch in [q for c in P.CHAPTERS for q in questions(c)]:
        for trap in [v for t in ch.get("traps", []) if re.search(r"\bLIKE\b", t) for v in like_variants(t.format(**V))]:
            assert conn.execute(sqlite_sql(trap)).fetchone(), "chapter %d: LIKE trap matches nothing: %r" % (ch["n"], trap)


def story_words(ch, prev_telegram, V):
    """The content words a student could LIKE: 5+ letters of the chapter's story, objective and the telegram before it."""
    text = " ".join([ch.get("story", ""), ch.get("objective", ""), prev_telegram]).format(**V)
    return sorted({fold(w) for w in re.findall(r"[^\W\d_]{5,}", text)})


def fold(s):
    """Lower case, accents dropped (normalise's first step): the telegram's LAISSE meets the data's laisse."""
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.category(c).startswith("M"))


def check_like_sweep(conn, V, P, known=()):
    """The Shortcut check's LIKE step, automated: LIKE '%w%' on any text column, for each word the chapter offers,
    never leaves one row holding the answer. Accents folded on both sides (a player adds the accent the upper-case
    telegram drops); each word as ILIKE, and as the terminal's case-sensitive LIKE in lower case, Capitalised and
    UPPER CASE. known: (chapter, word) pairs the English accepted before this check existed, in SWEEP_KNOWN."""
    keep = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.category(c).startswith("M"))
    cols = {}
    for t, c, v in text_cells(conn):
        cols.setdefault((t, c), None)
    rows = {t: conn.execute("SELECT * FROM %s" % t).fetchall() for (t, _) in cols}
    for (t, c) in cols:
        i = [r[1] for r in conn.execute("PRAGMA table_info(%s)" % t)].index(c)
        cells = [(r, keep(r[i])) for r in rows[t] if isinstance(r[i], str)]
        cols[(t, c)] = (cells, "\x00".join(x for _, x in cells), "\x00".join(x for _, x in cells).lower())
    prev, bad = "", []
    for ch in P.CHAPTERS:
        want = normalise(str(V[ch["answer_key"]]))
        for w in story_words(ch, prev, V):
            if (ch["n"], w) in known:
                continue
            for (t, c), (cells, joined, joined_ci) in cols.items():
                for pat, ci in [(w, True), (w, False), (w.capitalize(), False), (w.upper(), False)]:
                    if not 0 < (joined_ci if ci else joined).count(pat) <= 3:
                        continue
                    hits = [r for r, x in cells if pat in (x.lower() if ci else x)]
                    if len(hits) == 1 and any(normalise(str(x)) == want for x in hits[0] if x is not None):
                        bad.append("chapter %d: %s '%%%s%%' on %s.%s leaves one row with the answer" % (ch["n"], "ILIKE" if ci else "LIKE", pat, t, c))
        prev = ch["telegram"]
    assert not bad, "; ".join(bad)


def self_check(conn, V, mode="learn", P=None):
    """The plot's test: every solution yields its answer, every trap bites, the data is clean (check_data). P: a
    language's plot (plot.localised); learn builds also check that LIKE traps match and the LIKE sweep."""
    P = P or plot.localised()
    for step, ch in [q for c in P.CHAPTERS for q in questions(c)]:
        check_chapter(conn, V, ch)
        if step:   # chapter I's step 1 (learn): no spelling of the eve accepted
            ok = set(date_forms(V[ch["answer_key"]]))
            for w in ch["wrong"] + date_forms(V["eve_date"]):
                assert normalise(w) not in ok, "chapter 1 step 1 accepts %r" % w
    if mode == "compete":
        for ch in P.CHAPTERS[:8]:
            check_chapter(conn, V, ch, compete=True)
    else:
        check_like_traps(conn, V, P)
        check_like_sweep(conn, V, P, SWEEP_KNOWN if P.lang == "en" else ())
    check_data(conn, P.lang)
    json.dumps(chapters_json(V, mode, P, conn=conn))   # serialises; the misses' own checks run here (miss_hashes) (written with ensure_ascii for English, as UTF-8 otherwise)


# English shortcuts the sweep found when it was added (2026-12-04, P1 of the French and Spanish plan, which keeps the
# English data byte-identical): open, for the owner to close with a decoy and a trap. Empty since 2026-12-04 (Marcel
# closed by the ham report of the 17th naming the porter).
SWEEP_KNOWN = set()


# French and Spanish database text (plan section 2): a pass after the English build, learn seed 1912 only. A db map
# (db_fr.py, db_es.py) holds CELLS {table: {column: {english: translated}}} (whole cells; every distinct value of a
# listed column must be there), TELEGRAM [(english phrase, translated)] applied in order to telegram.text, optional
# VOCAB (the only words a translated telegram may hold, beside names and numbers) and FILM_LINES (the eggs' lines).
def translate_db(conn, dbmap):
    missing = []
    for t, by_col in dbmap.get("CELLS", {}).items():
        for c, m in by_col.items():
            upd = []
            for rowid, v in conn.execute("SELECT rowid, %s FROM %s" % (c, t)).fetchall():
                if v is None:
                    continue
                if v not in m:
                    missing.append("%s.%s %r" % (t, c, v))
                elif m[v] != v:
                    upd.append((m[v], rowid))
            conn.executemany("UPDATE %s SET %s = ? WHERE rowid = ?" % (t, c), upd)
    assert not missing, "db map lacks %d cells: %s" % (len(missing), "; ".join(sorted(set(missing))[:10]))
    if dbmap.get("TELEGRAM"):
        upd = [(translate_telegram(v, dbmap), rowid) for rowid, v in conn.execute("SELECT rowid, text FROM telegram")]
        conn.executemany("UPDATE telegram SET text = ? WHERE rowid = ?", upd)
    conn.commit()


def translate_telegram(text, dbmap):
    for en, tr in dbmap.get("TELEGRAM", []):
        text = text.replace(en, tr)
    vocab = dbmap.get("VOCAB")
    if vocab is not None:
        odd = [w for w in re.findall(r"[A-Z]+", text) if w not in vocab]
        assert not odd, "telegram %r keeps untranslated words %s" % (text, odd)
    return text


def cell_map(dbmap):
    """{english: translated} over every column of the db map, for the plot SQL's literals; one meaning per word."""
    out = {}
    for by_col in dbmap.get("CELLS", {}).values():
        for m in by_col.values():
            for en, tr in m.items():
                assert out.get(en, tr) == tr, "%r translates two ways" % en
                out[en] = tr
    return out


LANGS = ["en", "fr", "es"]


def language(lang):
    """A language's (plot overlay, db map) from plot_<lang>.py and db_<lang>.py, or None while plot_<lang>.py is not
    written. Without db_<lang>.py (P3: the story translated, the data not yet) the db map is None: the language plays
    the English database (write_lang ships no copy of it)."""
    import importlib
    try:
        ov = importlib.import_module("plot_" + lang)
    except ModuleNotFoundError:
        return None
    try:
        db = importlib.import_module("db_" + lang)
    except ModuleNotFoundError:
        return ov, None
    return ov, {k: getattr(db, k) for k in ["CELLS", "TELEGRAM", "VOCAB", "FILM_LINES"] if hasattr(db, k)}


def build_lang(conn_en, V, lang, overlay, dbmap):
    """A language's learn database and plot over the built English one (left untouched): (conn, P, chapters.json).
    dbmap None: no database text yet, so chapters.json sends the page to the English database (db "../mystery")."""
    shared = dbmap is None
    dbmap = dbmap or {}
    conn = sqlite3.connect(":memory:")
    conn_en.backup(conn)
    strict_conn(conn)
    translate_db(conn, dbmap)
    P = plot.localised(lang, overlay, cell_map(dbmap))
    code = translate_telegram(V["part2_code"], dbmap)
    self_check(conn, V, "learn", P)
    out = chapters_json(V, "learn", P, code, conn)
    if shared:
        out["db"] = "../mystery"   # loadDb's stem, relative to the page: the English database one folder up
    if "FILM_LINES" in dbmap:
        out["film_lines"] = dbmap["FILM_LINES"]
    return conn, P, out


def write_lang(conn, out, lang, site_dir="site"):
    d = os.path.join(site_dir, lang)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "mystery.sqlite")
    if os.path.exists(path):
        os.remove(path)
    if "db" not in out:   # its own database; else it plays the English one
        disk = sqlite3.connect(path)
        conn.backup(disk)
        disk.close()
    with open(os.path.join(d, "chapters.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1912)
    ap.add_argument("--season", type=int, help="build season-N.* for compete mode (re-draws the planted values)")
    ap.add_argument("--seasons", action="store_true", help="build every compete season, 1 to SEASONS (the deploy)")
    ap.add_argument("--queries", action="store_true", help="print every plot query and the schema as JSON (test_site.mjs)")
    ap.add_argument("--lang", choices=LANGS[1:], help="build only this language's learn files (site/<lang>/), from plot_<lang>.py and db_<lang>.py (or the English database while that is missing)")
    a = ap.parse_args(argv)
    if a.queries:
        print(json.dumps(plot_queries()))
        return
    if a.seasons:
        for n in range(1, SEASONS + 1):
            main(["--season", str(n)])
        return
    seed, mode = (a.season, "compete") if a.season else (a.seed, "learn")
    conn, V = build_db(seed)
    if a.lang:
        assert language(a.lang), "no plot_%s.py yet" % a.lang
    else:
        self_check(conn, V, mode)
        write_outputs(conn, V, mode=mode)
        print("ok: seed %d, %d chapters" % (seed, len(plot.CHAPTERS) if mode == "learn" else 8))
    if mode == "learn" and seed == 1912:   # French and Spanish: learn seed 1912 only, once their files exist
        for lang in [a.lang] if a.lang else LANGS[1:]:
            learn_dir = os.path.join("site", "learn", lang)
            if os.path.isdir(learn_dir):   # the handbook's folder: its bakery script and schema, whether or not the game is translated yet
                bakery.write(learn_dir, lang)
                erd.write_bakery(learn_dir)
            if language(lang):
                lconn, _, out = build_lang(conn, V, lang, *language(lang))
                write_lang(lconn, out, lang)
                print("ok: %s" % lang)


if __name__ == "__main__":
    main()
