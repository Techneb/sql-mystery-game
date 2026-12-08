import functools
import glob
import html
import json
import os
import re
import random
import unittest

import generate_db as g
import plot


@functools.lru_cache(maxsize=None)
def built(seed):
    """One build per seed for the whole run (about 20 s each), shared: never write to it, never close it."""
    return g.build_db(seed)

FIXTURE = [
    ("  Rupert Blakeney, Esq. ", "rupert blakeney"),
    ("rupert   blakeney", "rupert blakeney"),
    ("Lord Ashcombe", "ashcombe"),
    ("ASHCOMBE", "ashcombe"),
    ("75-2041", "752041"),
    ("75 2041", "752041"),
    ("27 rue des Martyrs", "27 des martyrs"),
    ("Suite 214", "214"),
    ("Mr. Grey", "grey"),
    ("Comtesse de Cagliostro", "cagliostro"),
    ("Cagliostro", "cagliostro"),
    ("Trunk no 7", "7"),
    ("A-7", "a7"), ("A 7", "a7"), ("A7", "a7"), ("Trunk no A-7", "a7"),
    ("Report id 4127", "4127"), ("Suite no 0214", "214"), ("Monsieur Ernest Grimaud", "ernest grimaud"),
    ("WIRE 2718 STOP", "2718"), ("STOP READING THE NOISE", "stop reading noise"), ("READING THE NOISE STOP", "reading noise"),
    ("stop", "stop"), ("STOP STOP", "stop"), ("27 rue des Martyrs, Paris", "27 des martyrs"), ("0", "0"), ("000", "0"),
    ("12 B 3", "12 b3"), ("B 12", "b12"), ("7 B X", "7 b x"), ("B 7a", "b 7a"), ("A7 12", "a7 12"), ("7a 12", "7a 12"), ("007", "7"),
]


class Normalise(unittest.TestCase):
    def test_fixture(self):
        for raw, want in FIXTURE + g.FIXTURE:
            self.assertEqual(g.normalise(raw), want, raw)

    def test_date_forms_spell_every_month_and_ordinal(self):
        for d, want in [(19120101, "1st january"), (19120101, "1 janvier"), (19120202, "2nd february"), (19120202, "2 fevrier"),
                        (19120303, "3rd march"), (19120303, "3 mars"), (19120411, "11th april"), (19120411, "11 avril"),
                        (19120421, "21st april"), (19120612, "12th june"), (19120612, "12 juin"), (19120623, "23rd june"), (19120625, "25th june")]:
            self.assertIn(want, g.date_forms(d), d)


class StrictSemantics(unittest.TestCase):
    """The build checks queries as the terminal runs them: LIKE case-sensitive (PostgreSQL), ILIKE as REGEXP."""
    def test_like_is_case_sensitive_and_ilike_is_not(self):
        c = g.empty_db()
        q = lambda sql: c.execute(g.sqlite_sql(sql)).fetchone()[0]
        self.assertEqual(q("SELECT 'Hotel Ritz' LIKE '%ritz%'"), 0)
        self.assertEqual(q("SELECT 'Hotel Ritz' ILIKE '%ritz%'"), 1)
        self.assertEqual(q("SELECT 'Hotel Ritz' NOT ILIKE 'hotel_r%'"), 0)
        self.assertEqual(q("SELECT '10%' ILIKE '10!%' ESCAPE '!'"), 1)
        self.assertEqual(q("SELECT 'a.c' ILIKE 'abc'"), 0)
        self.assertEqual(g.sqlite_sql("SELECT 1 WHERE a ILIKE 'ILIKE'"), "SELECT 1 WHERE a REGEXP 'ILIKE'")

    def test_left_right_and_cast_shorthand_run_as_in_postgresql(self):
        c = g.empty_db()
        row = c.execute(g.sqlite_sql("SELECT LEFT('Croissant', 3), RIGHT('Croissant', 4), RIGHT('Croissant', 0), "
                                     "RIGHT('Bun', 9), '7'::int, (1 + 2)::text, '2.5'::numeric * 2, '2026-03-05'::date")).fetchone()
        self.assertEqual(row, ("Cro", "sant", "", "Bun", 7, "3", 5.0, "2026-03-05"))
        self.assertEqual(g.sqlite_sql("SELECT a::int::text FROM t LEFT JOIN u ON 1 = 1 -- left(x, 1) 'a::b'"),
                         "SELECT CAST(CAST(a AS INTEGER) AS TEXT) FROM t LEFT JOIN u ON 1 = 1 -- left(x, 1) 'a::b'")

    def test_like_traps_are_also_checked_as_ilike(self):
        self.assertEqual(g.like_variants("SELECT 1 WHERE a LIKE '%x%'"), ["SELECT 1 WHERE a LIKE '%x%'", "SELECT 1 WHERE a ILIKE '%x%'"])
        self.assertEqual(g.like_variants("SELECT 1"), ["SELECT 1"])


class Schema(unittest.TestCase):
    def test_tables_and_fks(self):
        conn = g.empty_db()
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertEqual(tables, {"address", "person", "police_report", "hotel_register", "interview",
                                  "cab_ride", "bank_account", "bank_transaction", "telegram",
                                  "room_service", "train_ticket", "luggage", "lift_log", "suite"})
        fks = {(t, r[3], r[2]) for t in tables
               for r in conn.execute(f"PRAGMA foreign_key_list({t})")}
        self.assertIn(("bank_transaction", "counterparty_id", "bank_account"), fks)
        self.assertIn(("luggage", "ticket_id", "train_ticket"), fks)
        self.assertIn(("room_service", "suite", "suite"), fks)
        self.assertEqual(len(fks), 10)   # + the suite hub; interview, cab_ride and guest_card links come in link_tables
        conn.close()

    def test_links_after_the_build(self):
        conn, V = built(1912)
        self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
        fks = {(t, r[3], r[2]) for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
               for r in conn.execute(f"PRAGMA foreign_key_list({t})")}
        for link in [("interview", "person_id", "person"), ("cab_ride", "dropoff_address_id", "address"),
                     ("guest_card", "person_id", "person"), ("hotel_register", "suite", "suite")]:
            self.assertIn(link, fks)
        n, d = conn.execute("SELECT COUNT(*), COUNT(DISTINCT person_id) FROM guest_card").fetchone()
        self.assertEqual(n, d)   # one card per person: drawn 1:1
        cast = [c["name"] for c in plot.CAST]
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM guest_card g JOIN person p ON p.id = g.person_id WHERE p.name IN (%s)"
                                      % ",".join("?" * len(cast)), cast).fetchone()[0], 0)   # fun only: no card for a suspect


class Plant(unittest.TestCase):
    def test_learn_values_match_spec(self):
        V = g.plant_values(1912)
        self.assertEqual(V["plate"], "75-2041")
        self.assertEqual(V["fence_address"], "27 rue des Martyrs")
        self.assertEqual(V["shell_account"], 3213)
        self.assertEqual(V["lupin_alias"], "Rupert Blakeney")
        self.assertEqual(V["theft_date"], 19120518)

    def test_other_seed_differs_and_is_deterministic(self):
        a, b, c = g.plant_values(1913), g.plant_values(1913), g.plant_values(1912)
        self.assertEqual(a, b)
        self.assertNotEqual(a["plate"], c["plate"])
        self.assertNotEqual(a["shell_account"], c["shell_account"])
        self.assertEqual(a["lupin_alias"], c["lupin_alias"])   # cast is fixed, values move


class Noise(unittest.TestCase):
    def test_volumes_and_ascii(self):
        conn = g.empty_db()
        V = g.plant_values(1912)
        g.fill_noise(conn, V, random.Random(1))
        counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                  for t in ["person", "cab_ride", "bank_transaction", "telegram", "hotel_register"]}
        self.assertGreaterEqual(counts["person"], 5000)
        self.assertGreaterEqual(counts["cab_ride"], 20000)
        self.assertGreaterEqual(counts["hotel_register"], 5000)   # stays of 1-14 nights with gaps: about 5,500
        for t in ["person", "telegram", "interview", "police_report", "cab_ride"]:
            for row in conn.execute(f"SELECT * FROM {t}"):
                for v in row:
                    if isinstance(v, str):
                        v.encode("ascii")   # raises on non-ASCII
        self.assertIsNone(conn.execute("SELECT id FROM police_report WHERE id=?", (V["report_id"],)).fetchone())
        conn.close()

    def test_guests_stay_noise(self):
        import re
        films = re.search(r"FILM_LINES = \[([^\]]*)\]", open("site/badges.js").read()).group(1)
        films = re.findall(r'"([^"]+)"', films)
        planted = {c["name"] for c in plot.CAST} | {"Mr. Grey"}
        self.assertEqual(len(set(g.GUESTS)), len(g.GUESTS))
        for name in g.GUESTS:
            self.assertNotIn(name, planted)
            self.assertNotIn("'", name)
            self.assertFalse([f for f in films if f in name.lower()], name)

    def test_census_surnames_stay_unambiguous(self):
        planted = [c["name"] for c in plot.CAST] + plot.COMPETE_FENCE_NAMES + plot.COMPETE_TENANT_NAMES + ["Ernest Grimaud", "Marcel Duroc", "Bertram Hobbs", "Ada Pringle", "Hippolyte Morand", "Firmin Lagarde"]
        for name in planted:
            self.assertFalse([l for l in g.LAST if name.endswith(" " + l)], name)


class Discovery(unittest.TestCase):
    def test_must_contain_passes_and_fails(self):
        conn = g.empty_db()
        conn.execute("INSERT INTO interview VALUES (1,'Marcel Duroc',19120518,'the code is 42')")
        ok = dict(n=1, discovery=[dict(query="SELECT transcript FROM interview WHERE person_name='Marcel Duroc'", must_contain="42")])
        g.check_discovery(conn, {}, ok)   # must not raise
        ok_case = dict(n=1, discovery=[dict(query="SELECT transcript FROM interview WHERE person_name='Marcel Duroc'", must_contain="THE CODE")])
        g.check_discovery(conn, {}, ok_case)   # telegram text is upper-cased; the student reads it either way
        bad = dict(n=1, discovery=[dict(query="SELECT transcript FROM interview WHERE person_name='Marcel Duroc'", must_contain="99")])
        with self.assertRaises(AssertionError):
            g.check_discovery(conn, {}, bad)
        conn.close()

    def test_row_count_passes_and_fails(self):
        conn = g.empty_db()
        conn.execute("INSERT INTO interview VALUES (1,'A',19120518,'x')")
        conn.execute("INSERT INTO interview VALUES (2,'B',19120518,'y')")
        ok = dict(n=1, discovery=[dict(query="SELECT * FROM interview", row_count=2)])
        g.check_discovery(conn, {}, ok)
        bad = dict(n=1, discovery=[dict(query="SELECT * FROM interview", row_count=1)])
        with self.assertRaises(AssertionError):
            g.check_discovery(conn, {}, bad)
        conn.close()

    def test_missing_discovery_key_is_a_noop(self):
        conn = g.empty_db()
        g.check_discovery(conn, {}, dict(n=1))   # no "discovery" key at all -- must not raise
        conn.close()


class PartI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn, cls.V = built(1912)

    def test_each_trap_bites(self):
        for ch in plot.CHAPTERS[:8]:
            g.check_chapter(self.conn, self.V, ch)   # the solution returns exactly the answer, naive_rows, and every trap misses

    def test_plot_is_not_on_the_first_screen(self):
        # SELECT * without WHERE must show noise first (scatter_planted), May 1912 alone must not surface the report
        first = lambda sql: [r[0] for r in self.conn.execute(sql + " LIMIT 50")]
        self.assertNotIn("Marcel Duroc", first("SELECT person_name FROM interview"))
        self.assertNotIn(self.V["report_id"], first("SELECT id FROM police_report"))
        self.assertNotIn(self.V["report_id"], first("SELECT id FROM police_report WHERE date BETWEEN 19120501 AND 19120531"))
        self.assertNotIn(self.V["neighbour"], first("SELECT guest_name FROM hotel_register"))

    def test_first_query_shows_noise_only(self):
        # chapter I's box starts with app.js FIRST_QUERY (learn and compete): its rows must be plain noise in every build
        js = open("site/app.js").read()
        query = re.search(r'export const FIRST_QUERY = "([^"]+)"', js).group(1)
        self.assertEqual(query, "SELECT * FROM interview LIMIT 5")
        for seed in [1912] + list(range(1, g.SEASONS + 1)):
            conn, V = built(seed)
            for row in conn.execute(query):   # id, person_name, date, transcript, person_id
                self.assertIn(row[1], g.GUESTS + g.WITNESSES, (seed, row))   # a noise guest: no Duroc, Morand or cast
                self.assertIn(row[3], g.INTERVIEW_TEXT, (seed, row))         # a noise line, never a planted transcript
                if seed == 1912:   # learn: nor the night or the eve chapter I's step 1 asks about
                    self.assertNotIn(row[2], (V["theft_date"], V["eve_date"]), row)

    def test_pinned_ids_hide_among_the_noise(self):
        # D2: MAX(id), ORDER BY id DESC and id ranges land on noise (scatter_planted swaps every planted id but the
        # ones pinned in V, which are drawn inside the noise range); only the Part II code wire (9001) is meant to be found that way
        V, q = self.V, lambda sql: [r[0] for r in self.conn.execute(sql)]
        self.assertNotIn(q("SELECT MAX(id) FROM police_report")[0], (V["report_id"], V["compete_report_id"]))
        self.assertNotIn(q("SELECT MAX(id) FROM bank_account")[0], V["accounts"])
        self.assertTrue(100 <= q("SELECT b.id FROM bank_account b JOIN person p ON p.id = b.person_id WHERE p.name = 'Comtesse de Cagliostro'")[0] < 4100)
        self.assertLessEqual(q("SELECT amount FROM bank_transaction ORDER BY id DESC LIMIT 1")[0], 900)   # noise, not the chain
        planted = {c["name"] for c in plot.CAST} | {"Mr. Grey", "Comtesse de Cagliostro"}
        self.assertFalse(set(q("SELECT guest_name FROM hotel_register WHERE id >= 20000")) & planted)
        self.assertEqual(q("SELECT MAX(id) FROM telegram"), [9001])

    def test_id_joins_across_tables_do_not_list_the_plot(self):
        # a student joined police_report.id = interview.person_id (meaningless): when the hotel guests sat above the
        # census, only the cast's ids could meet another table's, and the 4 rows were the planted interviews
        for (t,) in self.conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name <> 'person'").fetchall():
            names = [n for (n,) in self.conn.execute("SELECT i.person_name FROM %s x JOIN interview i ON x.id = i.person_id" % t)]
            planted = [n for n in names if n not in g.GUESTS]
            self.assertLessEqual(10 * len(planted), len(names), (t, planted))

    def test_transcripts_write_dates_in_english(self):
        for (t,) in self.conn.execute("SELECT transcript FROM interview"):
            self.assertNotRegex(t, r"1912\d{4}")


class DateAnswer(unittest.TestCase):
    """Chapter I's step 1 (review 2026-10-31, findings 5 and 6): the date's spellings, and traps on many rows."""

    def test_short_spellings_of_the_night_and_of_the_eve(self):
        ok, eve = set(g.date_forms(19120518)), set(g.date_forms(19120517))
        for f in ["18th", "the 18th", "the night of the 18th", "Saturday 18th", "18/5", "5/18", "18/05", "1912-05-18", "05/18/1912"]:
            self.assertIn(g.normalise(f), ok, f)
            self.assertNotIn(g.normalise(f), eve, f)
        for f in ["17th", "the 17th", "the night of the 17th", "Friday 17th", "17/5"]:
            self.assertIn(g.normalise(f), eve, f)
            self.assertNotIn(g.normalise(f), ok, f)
        step = next(c for c in json.load(open("site/chapters.json"))["chapters"] if c["n"] == 1)["step1"]
        for f in ["17th", "the 17th"]:
            self.assertIn(g.sha(f), step["eve_sha256"], f)
        self.assertIn(g.sha("the 18th"), step["answer_sha256"])

    def test_any_day_and_month(self):
        forms = set(g.date_forms(19120903))   # a day under 10, a month after June
        for f in ["03/09/1912", "3/9/1912", "09/03/1912", "1912-09-03", "3 September 1912", "September 3rd", "the 3rd",
                  "Tuesday the 3rd of September", "mardi 3 septembre 1912", "3/9", "03/09"]:
            self.assertIn(g.normalise(f), forms, f)

    def test_a_trap_on_many_rows_of_the_answer_date_fails_the_build(self):
        conn, V = built(1912)
        st = plot.CHAPTERS[0]["step1"]
        many = "SELECT date FROM police_report WHERE date = {theft_date}"
        self.assertGreater(len(conn.execute(many.format(**V)).fetchall()), 1)
        with self.assertRaises(AssertionError):
            g.check_chapter(conn, V, {**st, "distinct": True, "traps": [many]})
        with self.assertRaises(AssertionError):
            g.check_chapter(conn, V, {**st, "distinct": True, "naive": many})
        g.check_chapter(conn, V, {**st, "distinct": True})   # the shipped traps all bite


class PartII(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn, cls.V = built(1912)

    def test_traps(self):
        for ch in plot.CHAPTERS[8:]:
            g.check_chapter(self.conn, self.V, ch)

    def test_part2_code_is_in_a_telegram(self):
        n = self.conn.execute("SELECT COUNT(*) FROM telegram WHERE text LIKE ?", ("%" + self.V["part2_code"] + "%",)).fetchone()[0]
        self.assertEqual(n, 1)


class Text(unittest.TestCase):
    def test_every_chapter_has_all_text_and_formats(self):
        V = g.plant_values(1912)
        for ch in plot.CHAPTERS:
            for k in ["title", "story", "objective", "answer_form", "telegram"]:
                self.assertIn(k, ch, ch["n"])
            for s in [ch["title"], ch["story"], ch["objective"], ch["answer_form"], ch["telegram"]]:
                s.format(**V).encode("ascii")
        self.assertEqual(len(plot.CAST), 6)
        for k, s in plot.WRONG_SUSPECTS.items():
            s.encode("ascii")
            self.assertEqual(k, g.normalise(k))


class Outputs(unittest.TestCase):
    def test_chapters_json_has_hashes_and_no_answers(self):
        conn, V = built(1912)
        j = g.chapters_json(V)
        self.assertEqual(len(j["chapters"]), 12)
        for ch in j["chapters"]:
            self.assertTrue(ch["answer_sha256"] and all(len(h) == 64 for h in ch["answer_sha256"]), ch["n"])
            self.assertEqual(ch["construct"], plot.CHAPTERS[ch["n"] - 1]["construct"])   # shown under the objective, not a secret
            self.assertNotIn("solution", ch)
            self.assertNotIn("naive", ch)
        dump = json.dumps(j)
        for secret in [V["plate"], str(V["shell_account"]), V["trunk_no"]]:
            self.assertNotIn(secret, dump)
        self.assertEqual(j["chapters"][7]["answer_sha256"], [g.sha(V["lupin_alias"]), g.sha("Blakeney")])
        self.assertEqual(j["chapters"][9]["answer_sha256"], [g.sha("grey")])   # one token: no second spelling
        self.assertEqual(j["part2_code_sha256"], [g.sha("STOP READING THE NOISE"), g.sha("READING THE NOISE")])
        self.assertEqual(g.normalise(json.loads(dump)["normalise_fixture"][0][0]), "phileas fogg")
        # D4: no chapter's story or objective quotes an earlier chapter's answer (nor its surname), the lift times stay in the data
        answers = [g.normalise(str(V[ch["answer_key"]])) for ch in plot.CHAPTERS]
        for i, ch in enumerate(j["chapters"]):
            text = (ch["story"] + " " + ch["objective"]).lower()
            for a in answers[:i]:
                for needle in {a, a.split()[-1]}:
                    self.assertNotIn(needle, text, "chapter %d quotes %r" % (ch["n"], needle))
            for k in ("title", "story", "objective", "telegram"):
                for t in ("02:05", "03:10"):
                    self.assertNotIn(t, ch[k], (ch["n"], k))

    def test_solution_sql_runs_per_chapter(self):
        conn, V = built(1912)
        blocks = [b for b in g.solution_sql(V).split("\n\n") if any(not l.startswith("--") for l in b.strip().splitlines())]
        self.assertEqual(len(blocks), 13)   # twelve chapters and the Part II code
        for b in blocks:
            code = "\n".join(l for l in b.splitlines() if not l.startswith("--"))
            stmts = [q.strip() for q in code.split(";") if q.strip()]   # formatted: one statement spans several lines
            self.assertGreaterEqual(len(stmts), 1)
            for s in stmts[:-1]:
                conn.execute(s)   # discovery queries must not error
            self.assertEqual(len(conn.execute(stmts[-1]).fetchall()), 1)


class Compete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn, cls.V = built(7)   # any non-1912 seed exercises the re-seeded path

    def test_each_compete_trap_bites(self):
        for ch in plot.CHAPTERS[:8]:
            g.check_chapter(self.conn, self.V, ch, compete=True)

    def test_compete_chapters_json_is_part1_only(self):
        j = g.chapters_json(self.V, mode="compete")
        self.assertEqual(len(j["chapters"]), 8)
        self.assertNotIn("endings", j)
        # answers are checked in the browser, like learning mode: one hash list per chapter, no other hash
        self.assertEqual([k for k in j if "sha256" in k], [])
        self.assertTrue(all(ch["answer_sha256"] for ch in j["chapters"]))
        self.assertNotIn("CHAPTER IX", j["chapters"][7]["telegram"])   # compete has no chapter IX
        self.assertIn("CHAPTER IX", g.chapters_json(self.V)["chapters"][7]["telegram"])
        self.assertEqual(j["chapters"][3]["construct"], "GROUP BY / HAVING")
        self.assertEqual(j["chapters"][5]["construct"], "JOIN x3 + GROUP BY + HAVING")   # no SUM in compete ch6
        learn = g.chapters_json(self.V)["chapters"]
        for c, l in zip(j["chapters"][:7], learn):   # learn telegrams point at learn traps (pounds, loupe, Ritz desk)
            if c["n"] != 3:
                self.assertNotEqual(c["telegram"], l["telegram"], c["n"])
        self.assertEqual([c["title"] for c in j["chapters"] if c["title"] != learn[c["n"] - 1]["title"]],
                         ["The Night Manager", "Below the Royal Pair", "The Busiest Hour", "The Last Order Before Dawn"])

    def test_season_files_carry_hashes_the_compete_solutions_match(self):
        conn, V = built(1)
        j = g.chapters_json(V, mode="compete")
        for ch, d in zip(plot.CHAPTERS[:8], j["chapters"]):
            (val,) = conn.execute(ch["solution_compete"].format(**V)).fetchone()
            self.assertEqual(d["answer_sha256"][0], g.sha(val), ch["n"])
            self.assertEqual(len(d["answer_sha256"]), 2 if ch["n"] == 5 else 1)   # the jeweller's surname alone too
            self.assertNotIn(g.normalise(str(val)), json.dumps(j["chapters"][ch["n"] - 1]).lower(), ch["n"])
        self.assertEqual(j["normalise_fixture"], g.FIXTURE)   # ?selftest still checks the normaliser
        self.assertEqual(g.SEASONS, 5)

    def test_compete_stories_ship_and_give_nothing_away(self):
        j = g.chapters_json(self.V, mode="compete")
        for ch, out in zip(plot.CHAPTERS[:8], j["chapters"]):
            self.assertEqual(out["story"], ch["story_compete"].format(**self.V), ch["n"])   # the season file carries it
            ch["story_compete"].encode("ascii")
        self.assertIn("Hippolyte Morand", j["chapters"][0]["story"])   # a named witness, not a role
        for seed in range(1, 21):
            V = g.plant_values(seed)
            planted = [v for k, v in V.items() if (k.startswith("compete_") or k == "ortega_suite")
                       and k != "compete_fence_number"]   # a bare 12 is ch7's clock; compete_fence_address covers it
            for ch in plot.CHAPTERS[:8]:
                text = " %s " % g.normalise(ch["story_compete"].format(**V))
                for v in planted + [V[ch["answer_key_compete"]]]:
                    self.assertNotIn(" %s " % g.normalise(str(v)), text, (seed, ch["n"], v))

    def test_compete_solutions_differ_structurally_from_learn(self):
        # owner, 2026-10-10: a learn query with new WHERE values must not solve a compete chapter. With every literal
        # (string, number) blanked out, no compete solution reads like its learn solution.
        import re
        skeleton = lambda sql: " ".join(re.sub(r"\b\d+\b", "?", re.sub(r"'(?:[^']|'')*'", "?", sql)).lower().split())
        for ch in plot.CHAPTERS[:8]:
            learn, compete = skeleton(ch["solution"].format(**self.V)), skeleton(ch["solution_compete"].format(**self.V))
            self.assertNotEqual(learn, compete, ch["n"])
        # each compete shape, and not its learn twin: the window and the exclusion, the offset past a tie, distinct
        # days, the interview join, equal halves, the busiest box, the last order before dawn
        shapes = {1: "between ? and ? and type <> ?", 2: "limit ? offset ?", 4: "count(distinct date) >= ?",
                  5: "join interview", 6: "min(t.amount) = max(t.amount)", 7: "order by count(*) desc", 8: "order by time desc"}
        for ch in plot.CHAPTERS[:8]:
            if ch["n"] in shapes:
                self.assertIn(shapes[ch["n"]], skeleton(ch["solution_compete"].format(**self.V)), ch["n"])
                self.assertNotIn(shapes[ch["n"]], skeleton(ch["solution"].format(**self.V)), ch["n"])
        pattern = re.search(r"LIKE '([^']*)'", plot.CHAPTERS[2]["solution_compete"].format(**self.V)).group(1)
        self.assertIn("_", pattern)   # ch3: single-figure wildcards, where learn has a prefix and %
        self.assertNotIn("%", pattern)
        self.assertIn("%", plot.CHAPTERS[2]["solution"])

    def test_compete_values_vary_by_season(self):
        v7, v8 = g.plant_values(7), g.plant_values(8)
        self.assertNotEqual(v7["compete_plate"], v8["compete_plate"])
        self.assertNotEqual(v7["compete_shell_account"], v8["compete_shell_account"])
        self.assertNotEqual(v7["compete_fence_name"], v8["compete_fence_name"])
        self.assertEqual(len({g.plant_values(s)["compete_fence_name"] for s in range(1, g.SEASONS + 1)}), g.SEASONS)   # one fence per season

    def test_compete_suite8_changes_from_season_to_season(self):
        # review R2-18: a class that played last week's season cannot type its chapter VIII answer
        suites = [g.plant_values(n)["compete_suite8"] for n in range(1, 21)]
        self.assertTrue(all(a != b for a, b in zip(suites, suites[1:])), suites)
        self.assertEqual(len(set(suites[:4])), 4, suites)

    def test_compete_telegram_id_never_collides_with_night_telegram_id(self):
        # seed 232462 drew the same value for both before Task 2 Step 1's redraw loop was added
        for seed in (232462, 7, 8, 1912):
            V = g.plant_values(seed)
            self.assertNotEqual(V["compete_telegram_id"], V["night_telegram_id"], seed)
        g.build_db(232462)   # must not raise sqlite3.IntegrityError

    def test_compete_fence_address_never_collides_with_learn_fence_address(self):
        # seed 775892 drew (45, "rue des Martyrs") for both before Task 1 Step 4's guard was added --
        # without the guard, chapter 5/6 learn solutions silently resolved to the compete fence's name
        for seed in (775892, 7, 8, 1912):
            V = g.plant_values(seed)
            self.assertNotEqual((V["compete_fence_number"], V["compete_fence_street"]),
                                 (V["fence_number"], V["fence_street"]), seed)
        conn, V = g.build_db(775892)
        self.assertEqual(g.check_chapter(conn, V, plot.CHAPTERS[4]), 5)   # ch5 naive_rows, i.e. the real check still passes


class Erd(unittest.TestCase):
    def test_rows_follow_reveal_order(self):
        import erd
        conn, V = built(1912)
        tables, fks = erd.read_schema(conn)
        pos = erd.layout(tables, fks, [ch["tables"] for ch in plot.CHAPTERS])
        seen = []
        for k, ch in enumerate(plot.CHAPTERS):   # chapter N's tables are the top rows: later ones only ever go below
            seen += ch["tables"]
            later = [t for c in plot.CHAPTERS[k + 1:] for t in c["tables"]]
            if seen and later:
                self.assertLessEqual(max(pos[t][2] for t in seen), min(pos[t][2] for t in later), ch["n"])
        a, b = plot.CHAPTERS[0]["tables"]
        self.assertEqual(pos[a][2], pos[b][2])   # chapter 1's two tables share a row
        for t, _, ref in fks:   # never a line between two tables of one row
            self.assertNotEqual(pos[t][2], pos[ref][2], t)

    def test_svg_draws_every_table_and_key(self):
        import erd
        conn = g.empty_db()
        s = erd.svg(conn)
        self.assertEqual(s.count('class="table"'), 14)   # 13 + suite; guest_card is added later, by link_tables
        self.assertEqual(s.count('class="fk"'), 10)
        self.assertIn('data-table="lift_log"', s)
        self.assertNotIn("-&gt;", s)
        self.assertNotIn("->", s)
        self.assertEqual(s.count('class="key pk"'), 14)
        self.assertEqual(s.count('class="key fk"'), 10)
        s.encode("ascii")
        conn.close()

    def test_every_column_shows_its_type_right_aligned(self):
        import erd, re
        conn, V = built(1912)
        tables, _ = erd.read_schema(conn)
        s = erd.svg(conn, [ch["tables"] for ch in plot.CHAPTERS])
        for t, cols in tables.items():
            block = s.split('data-table="%s"' % t)[1].split("</g>")[0]
            types = re.findall(r'<text class="type" x="(\d+)" y="\d+" text-anchor="end">(\w+)</text>', block)
            self.assertEqual([typ for _, typ in types], [typ for _, typ, _, _ in cols], t)
            self.assertTrue(all(typ for _, typ, _, _ in cols), t)   # every column declares a type
            self.assertEqual({int(x) for x, _ in types}, {erd.W - 6}, t)
            for c, typ, _, _ in cols:   # name and type never meet (widths measured in Chrome, rounded up)
                self.assertLessEqual(21 + erd.NAME_PX * len(c) + 8 + erd.TYPE_PX * len(typ), erd.W - 6, "%s.%s" % (t, c))

    def test_lines_clear_every_table(self):
        import erd
        conn, V = built(1912)
        tables, fks = erd.read_schema(conn)
        pos = erd.layout(tables, fks, [ch["tables"] for ch in plot.CHAPTERS])
        for e in erd.fk_paths(tables, fks, pos):
            for name, (_, x, y, w, h) in pos.items():
                for px, py in e["points"]:
                    self.assertFalse(x < px < x + w and y + 1 < py < y + h - 1, "%s.%s line crosses %s" % (e["t"], e["col"], name))
        # no two lines share a leg: legs on the same line (same x, or same y) never overlap
        legs = [(e["t"] + "." + e["col"], (min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
                for e in erd.fk_paths(tables, fks, pos) for (ax, ay), (bx, by) in e["segments"] if (ax, ay) != (bx, by)]
        for n1, (x1, y1, X1, Y1) in legs:
            for n2, (x2, y2, X2, Y2) in legs:
                if n1 >= n2:
                    continue
                if x1 == X1 == x2 == X2:    # two vertical legs on the same x
                    self.assertFalse(min(Y1, Y2) - max(y1, y2) > 0.5, "%s and %s overlap" % (n1, n2))
                if y1 == Y1 == y2 == Y2:    # two horizontal legs on the same y
                    self.assertFalse(min(X1, X2) - max(x1, x2) > 0.5, "%s and %s overlap" % (n1, n2))
        # no two relationship lines cross
        paths = erd.fk_paths(tables, fks, pos)
        self.assertEqual(erd.crossings([(e, [e["end"]] + [b for _, b in e["segments"]]) for e in paths]), 0)
        self.assertIn(erd.cardinality(conn, "person", "address_id"), "N")

    def test_bakery_schema_follows_the_same_rules_and_is_current(self):
        import bakery
        import erd
        with open("site/learn/database.html") as f:
            live = erd.bakery_conn(f.read())
        for conn, names in ((live, None), (bakery.conn(), ["customer", "order_item", "orders", "product", "refund", "staff", "staff_leave"])):
            tables, fks = erd.read_schema(conn)
            if names:
                self.assertEqual(sorted(tables), names)
            loops = [t for t, _, ref in fks if t == ref]   # a self-reference is a loop beside its table, drawn by svg()
            pos = erd.layout(tables, fks, erd.BAKERY_ROWS)
            paths = erd.fk_paths(tables, fks, pos)
            self.assertEqual(len(paths), len(fks) - len(loops))
            for e in paths:
                self.assertNotEqual(pos[e["t"]][2], pos[e["ref"]][2], e["t"])
                for name, (_, x, y, w, h) in pos.items():
                    for px, py in e["points"]:
                        self.assertFalse(x < px < x + w and y + 1 < py < y + h - 1, "%s.%s line crosses %s" % (e["t"], e["col"], name))
                        if name in loops:   # nor the loop beside it
                            self.assertFalse(x + w <= px <= x + w + 24 and y <= py <= y + h, "%s.%s line crosses %s's loop" % (e["t"], e["col"], name))
            self.assertEqual(erd.crossings([(e, [e["end"]] + [b for _, b in e["segments"]]) for e in paths]), 0)
            for t, cols in tables.items():
                for c, typ, _, _ in cols:
                    self.assertTrue(typ, "%s.%s" % (t, c))
                    self.assertLessEqual(21 + erd.NAME_PX * len(c) + 8 + erd.TYPE_PX * len(typ), erd.W - 6, "%s.%s" % (t, c))
            s = erd.svg(conn, chapters=erd.BAKERY_ROWS)
            self.assertEqual(s.count('class="fk"'), len(fks))
            s.encode("ascii")
        s = erd.svg(live, chapters=erd.BAKERY_ROWS)
        for page in erd.BAKERY_PAGES:   # the pages carry the current drawing: python3 generate_db.py rewrites it
            with open("site/learn/" + page) as f:
                m = erd.BAKERY_MARK.search(f.read())
            self.assertTrue(m, page)
            self.assertEqual(m.group(0), m.group(1) + s + m.group(2), page + ": run python3 generate_db.py")


class Bakery(unittest.TestCase):
    """bakery.py: the handbook's database, seeded and deterministic, every planted case present (bakery.check)."""
    def test_is_deterministic(self):
        import bakery
        import hashlib
        self.assertEqual(bakery.script(), bakery.script())
        # pinned: a change here changes every pasted result; rerun bakery.py --paste and reread the pages
        self.assertEqual(hashlib.sha256(bakery.script().encode()).hexdigest(),
                         "8eb38c2785478b905b60f1b8c843618e7cafc99cdc8dacd6e284eda730313581")

    def test_every_planted_case_is_in_the_data(self):
        import bakery
        bakery.check()   # raises on the first planted case missing

    def test_the_page_carries_the_live_script_and_counts(self):
        import bakery
        with open("site/learn/database.html") as f:
            page = f.read()
        self.assertEqual(html.unescape(bakery.SCRIPT_MARK.search(page).group(0)).count(bakery.script()), 1,
                         "run python3 generate_db.py")
        self.assertIn(bakery.counts(), page)
        self.assertNotIn("<span", bakery.SCRIPT_MARK.search(page).group(0), "the script block stays plain")

    def test_paste_rewrites_a_stale_table(self):
        import bakery
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open("site/learn/database.html") as f:
                db = f.read()
            with open(os.path.join(d, "database.html"), "w") as f:
                f.write(db)
            page = os.path.join(d, "p.html")
            with open(page, "w") as f:
                f.write('<pre><code>SELECT name FROM product WHERE id &lt; 3 ORDER BY id;</code></pre>\n<table class="result">\n<tr><th>x</th></tr>\n</table>')
            self.assertEqual(bakery.paste([page], d), [page])
            with open(page) as f:
                self.assertIn('<table class="result">\n<tr><th>name</th></tr>\n<tr><td>Baguette</td></tr>\n<tr><td>Sourdough loaf</td></tr>\n</table>', f.read())
            self.assertEqual(bakery.paste([page], d), [])   # idempotent


class HandbookResults(unittest.TestCase):
    """Every handbook query with a pasted result prints exactly what it returns (CLAUDE.md, Handbook)."""
    PAIR = re.compile(r'<pre><code>((?:(?!</code>)[\s\S])*)</code></pre>\n<table class="result">([\s\S]*?)</table>')
    # (page, phrase, query, value): each number the prose takes from a result, rerun.
    # TODO Task 1.2: the reviewers' findings ("the same 2.84", database.html's counts) go here.
    QUOTED = []

    # English, then each language folder that exists: its pages rerun on its own bakery (its database.html's script).
    DIRS = ["site/learn"] + [d for d in ("site/learn/fr", "site/learn/es") if os.path.isdir(d)]

    def blocks(self, d="site/learn"):
        for f in sorted(glob.glob(d + "/*.html")):   # any page: examples move between pages
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
            for m in self.PAIR.finditer(text):
                rows = [[html.unescape(c) for c in re.findall(r"<t[hd]>([^<]*)</t[hd]>", tr)]
                        for tr in re.findall(r"<tr>([\s\S]*?)</tr>", m.group(2))]
                yield f, html.unescape(re.sub(r"</?span[^>]*>", "", m.group(1))), rows

    def conn(self, reverse=0, d="site/learn"):
        import erd
        with open(d + "/database.html", encoding="utf-8") as f:
            conn = g.strict_conn(erd.bakery_conn(f.read()))
        conn.execute("PRAGMA reverse_unordered_selects = %d" % reverse)
        return conn

    def run_all(self, reverse, d="site/learn"):
        conn = self.conn(reverse, d)
        for f, sql, rows in self.blocks(d):
            cur = conn.execute(g.sqlite_sql(sql))
            got = [[c[0] for c in cur.description]] + [["NULL" if v is None else str(v) for v in r] for r in cur.fetchall()]
            yield f, sql, rows, got

    def paste_hint(self, f):
        lang = f.split("/")[-2]
        return "python3 bakery.py %s--paste %s" % ("" if lang == "learn" else "--lang %s " % lang, f.split("/")[-1])

    def test_every_pasted_result_is_the_real_one(self):
        self.assertEqual(len(self.DIRS), 3, "the French and Spanish handbooks are checked too")
        for d in self.DIRS:
            n = 0
            for f, sql, rows, got in self.run_all(0, d):
                n += 1
                with self.subTest(f):   # every stale page listed, not just the first
                    self.assertEqual(got, rows, f + ": run " + self.paste_hint(f) + ": " + sql)
            self.assertEqual(n, 146, d)   # bump when an example is added: a block the regex misses is a block unchecked

    def test_each_language_runs_on_its_own_bakery(self):
        """The same rows, ids and numbers in every language; only words differ, and they do differ."""
        en = self.conn()
        for d in self.DIRS[1:]:
            other = self.conn(d=d)
            for (t,) in en.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name").fetchall():
                a, b = (c.execute("SELECT * FROM %s ORDER BY rowid" % t).fetchall() for c in (en, other))
                self.assertEqual(len(a), len(b), d + ": " + t)
                num = lambda rows: [[v for v in r if not isinstance(v, str)] for r in rows]
                self.assertEqual(num(a), num(b), d + ": the numbers of " + t)
            names = lambda c: c.execute("SELECT name FROM product ORDER BY id").fetchall()
            self.assertNotEqual(names(en), names(other), d + ": translated product names")

    def test_printed_order_does_not_depend_on_scan_order(self):
        for d in self.DIRS:
            for f, sql, rows, got in self.run_all(1, d):
                with self.subTest(f):
                    self.assertEqual(got, rows, f + " (reversed scans): add a tie-breaker to ORDER BY: " + sql)

    def test_multi_row_examples_say_their_order(self):
        for d in self.DIRS:
            for f, sql, rows in self.blocks(d):
                if len(rows) > 2:
                    self.assertRegex(sql, r"(?i)\bORDER BY\b", f + ": " + sql)

    def test_examples_stay_short(self):
        for d in self.DIRS:
            for f, sql, rows in self.blocks(d):
                if not f.endswith("exercises.html"):   # exercises are held to 10 rows by review, not here
                    with self.subTest(f):
                        self.assertLessEqual(len(rows) - 1, 12, f + ": " + sql)

    def test_numbers_quoted_in_prose(self):
        conn = self.conn()
        for page, phrase, sql, value in self.QUOTED:
            with open("site/learn/" + page) as f:
                self.assertIn(phrase, f.read(), page)
            self.assertEqual(str(conn.execute(g.sqlite_sql(sql)).fetchone()[0]), value, page + ": " + phrase)


class Suspects(unittest.TestCase):
    def test_notes_never_give_away_the_chapter_being_played(self):
        V = g.plant_values(1912)
        chapters = {ch["n"]: ch for ch in plot.CHAPTERS}
        for s in plot.CAST:
            self.assertIn(s["meet"], chapters)
            surname = s["name"].split()[-1]
            named = chapters[s["meet"]]["story"].format(**V)
            if V[chapters[s["meet"] - 1]["answer_key"]] == s["name"]:   # Ashcombe, Blakeney: the previous chapter's result named them
                named += s["name"]
            self.assertIn(surname, named, "%s is met in chapter %d, whose story names them" % (s["name"], s["meet"]))
            for n, text in s["notes"]:
                for d in chapters[n].get("discovery", []):
                    needles = d.get("must_contain", [])
                    for needle in [needles] if isinstance(needles, str) else needles:
                        self.assertNotIn(needle.format(**V).lower(), text.lower(), "%s note %d" % (s["name"], n))
                self.assertNotIn(str(V[chapters[n]["answer_key"]]).lower(), text.lower(), "%s note %d" % (s["name"], n))
                text.encode("ascii")


class WhereToLook(unittest.TestCase):
    """The Hint's second level: learn only, ASCII, no answer or withheld fact of its chapter or a later one."""
    def test_learn_lines_hold_no_answer(self):
        V = built(1912)[1]
        learn = {c["n"]: c for c in g.chapters_json(V)["chapters"]}
        seen = set()
        for ch in plot.CHAPTERS:
            seen.update(ch["tables"])
            text = learn[ch["n"]]["where"]
            self.assertEqual(text, ch["where"])
            text.encode("ascii")
            for t in re.findall(r"`([^`]*)`", text):   # each backticked name a revealed table (it becomes a schema link)
                self.assertIn(t, seen, "chapter %d names %s" % (ch["n"], t))
            for later in plot.CHAPTERS[ch["n"] - 1:]:
                self.assertNotIn(str(V[later["answer_key"]]).lower(), text.lower(), "where %d" % ch["n"])
                for d in later.get("discovery", []):
                    needles = d.get("must_contain", [])
                    for needle in [needles] if isinstance(needles, str) else needles:
                        self.assertNotIn(needle.format(**V).lower(), text.lower(), "where %d" % ch["n"])

    def test_compete_has_none(self):
        for c in g.chapters_json(built(7)[1], mode="compete")["chapters"]:
            self.assertNotIn("where", c)


class HowItsDone(unittest.TestCase):
    """The solved chapter's walkthrough: encrypted under its answer in learn, absent in compete, story rules in its steps."""
    def test_ships_encrypted_and_opens_with_every_accepted_form(self):
        V = built(1912)[1]
        js = g.chapters_json(V)
        raw = json.dumps(js)
        for ch, c in zip(plot.CHAPTERS, js["chapters"]):
            forms = g.answer_forms(V[ch["answer_key"]], g.is_name(ch))
            self.assertEqual([g.sha(f) for f in forms], c["answer_sha256"])   # same forms, same order as the hashes
            payload = g.howto_payload(V, ch)
            for i, f in enumerate(forms):
                self.assertEqual(g.howto_open(c["howto"], f, i), payload)
            self.assertIsNone(g.howto_open(c["howto"], "wrong answer", 0))
            for s in payload["steps"] + [q for _, q in payload["sql"]] + [n for n, _ in payload["sql"] if len(n) > 20]:
                self.assertNotIn(json.dumps(s)[1:-1], raw)   # nothing readable in the public file
        self.assertEqual(json.dumps(g.chapters_json(V)), raw)   # deterministic: a rebuild does not churn the file

    def test_steps_keep_the_story_rules(self):
        V = built(1912)[1]
        answers = [f for ch in plot.CHAPTERS for f in g.answer_forms(V[ch["answer_key"]], g.is_name(ch))]
        planted = {str(x) for v in V.values() for x in (v if isinstance(v, (list, tuple)) else [v]) if len(str(x)) >= 3}
        for ch in plot.CHAPTERS:
            self.assertTrue(3 <= len(ch["howto"]) <= 6, ch["n"])
            story = ch["story"].format(**V).lower()
            for s in ch["howto"]:
                s.encode("ascii")
                words = " %s " % g.normalise(s)
                for a in answers:
                    self.assertNotIn(" %s " % a, words, "chapter %d step names an answer" % ch["n"])
                for p in planted:
                    if p.lower() not in story:
                        self.assertNotIn(p.lower(), s.lower(), "chapter %d step names %r" % (ch["n"], p))

    def test_compete_has_none(self):
        for c in g.chapters_json(built(7)[1], mode="compete")["chapters"]:
            self.assertNotIn("howto", c)


class ChapterSeven(unittest.TestCase):
    def test_the_letter_is_only_in_the_suspects(self):
        ch = [c for c in plot.CHAPTERS if c["n"] == 7][0]
        for k in ("story", "objective", "title"):
            for leak in (" R.", " an R", "'R.'", "signs R"):
                self.assertNotIn(leak, ch[k], k)
        ortega = [c for c in plot.CAST if c["name"] == "Raul Ortega"][0]
        self.assertLessEqual(ortega["meet"], 7)   # always in the gallery by chapter 7
        card = ortega["bio"] + " ".join(t for n, t in ortega["notes"] if n <= 7)
        self.assertIn("an R", card)
        self.assertIn("also signs R", card)


class Board(unittest.TestCase):
    def test_every_card_says_what_its_answer_is(self):
        for mode, seed in (("learn", 1912), ("compete", 7)):
            for ch in g.chapters_json(built(seed)[1], mode)["chapters"]:
                self.assertTrue(ch["board"], (mode, ch["n"]))


class SolutionSql(unittest.TestCase):
    def test_formatter_matches_the_site(self):
        import re
        with open("site/terminal.js") as f:
            js = f.read()
        words = lambda name: set(" ".join(re.findall(r'"([a-z_ ]+)"', re.search(r"const %s = new Set\(([\s\S]*?)\);" % name, js).group(1))).split())
        self.assertEqual(words("SQL_KEYWORDS"), g.SQL_KEYWORDS)
        self.assertEqual(words("SQL_FUNCS"), g.SQL_FUNCS)
        for ch in plot.CHAPTERS:
            q = ch["solution"].format(**g.plant_values(1912)) + ";"
            f = g.format_sql(q)
            self.assertEqual(re.sub(r"\s+", "", f).lower(), re.sub(r"\s+", "", q).lower())
            self.assertEqual(g.format_sql(f), f)

    def test_no_chapter_repeats_a_query(self):
        for ch in plot.CHAPTERS:
            for key in ("discovery", "discovery_compete"):
                queries = [d["query"] for d in ch.get(key, [])]
                self.assertEqual(len(queries), len(set(queries)), "chapter %d %s" % (ch["n"], key))


def english_overlay():
    """plot.py's own text as an overlay (the identity check of the French and Spanish machinery)."""
    chs = plot.CHAPTERS
    return dict(TEXT={c["n"]: {f: c[f] for f in plot.LEARN_TEXT} for c in chs},
                WHERE={c["n"]: c["where"] for c in chs}, HOWTO={c["n"]: c["howto"] for c in chs},
                BOARD={c["n"]: c["board"] for c in chs}, EXPLAIN={c["n"]: c["explain"] for c in chs if c.get("explain")},
                STEP1={k: chs[0]["step1"][k] for k in ["objective", "answer_form", "board", "where"]},
                DISCOVERY={c["n"]: [{k: d[k] for k in ["must_contain", "note"] if k in d} for d in c.get("discovery", [])] for c in chs},
                CAST={c["name"]: {"bio": c["bio"], "notes": c["notes"]} for c in plot.CAST},
                WRONG_SUSPECTS=plot.WRONG_SUSPECTS, WRONG_DEFAULT=plot.WRONG_DEFAULT, ENDINGS=plot.ENDINGS,
                MISSES={k: {m["id"]: m["reply"] for m in ms} for k, ms in plot.MISSES.items()},
                SQL_LABELS={}, LIKE={})


def english_dbmap(conn):
    cols = [("police_report", "type"), ("cab_ride", "currency"), ("room_service", "item"), ("person", "occupation"),
            ("interview", "transcript"), ("police_report", "description")]
    cells = {}
    for t, c in cols:
        cells.setdefault(t, {})[c] = {v: v for (v,) in conn.execute("SELECT DISTINCT %s FROM %s WHERE %s IS NOT NULL" % (c, t, c))}
    return dict(CELLS=cells, TELEGRAM=[("STOP", "STOP")])


class Languages(unittest.TestCase):
    """French and Spanish machinery (plan 2026-12-04-french-spanish, P1): overlays, database pass, checks."""
    def test_english_to_english_overlay_builds_identical_outputs(self):
        conn, V = built(1912)
        lconn, P, out = g.build_lang(conn, V, "en", english_overlay(), english_dbmap(conn))
        self.assertEqual(list(lconn.iterdump()), list(conn.iterdump()))
        self.assertEqual(json.dumps(out), json.dumps(g.chapters_json(V, conn=conn)))

    def test_a_language_overlay_must_cover_every_text(self):
        ov = english_overlay()
        plot.localised("fr", ov)   # complete: builds
        del ov["TEXT"][3]["story"], ov["HOWTO"][7], ov["MISSES"][2]["victim"]
        with self.assertRaisesRegex(AssertionError, r"HOWTO\[7\].*TEXT\[3\]\.story.*MISSES\[2\]\.victim"):
            plot.localised("fr", ov)

    def test_plot_sql_literals_follow_the_cell_and_like_maps(self):
        P = plot.localised("en", {"LIKE": {"%sapphire%": "%saphir%"}, "SQL_LABELS": {}}, {"theft": "vol", "Hotel Ritz": "Hotel Ritz"})
        ch = P.CHAPTERS[0]
        self.assertIn("type = 'vol'", ch["solution"])
        self.assertIn("LIKE '%saphir%'", " ".join(ch["traps"]))
        self.assertIn("type = 'vol'", ch["step1"]["naive"])
        self.assertIn("type = 'theft'", plot.CHAPTERS[0]["solution"])   # plot.py untouched

    def test_a_missing_cell_or_word_fails_the_build(self):
        conn = g.strict_conn(__import__("sqlite3").connect(":memory:"))
        built(1912)[0].backup(conn)
        with self.assertRaisesRegex(AssertionError, "lacks"):
            g.translate_db(conn, {"CELLS": {"police_report": {"type": {"theft": "vol"}}}})
        with self.assertRaisesRegex(AssertionError, "untranslated"):
            g.translate_telegram("PAYMENT RECEIVED STOP", {"TELEGRAM": [("PAYMENT", "PAIEMENT")], "VOCAB": {"PAIEMENT", "STOP"}})
        self.assertEqual(g.translate_telegram("PAYMENT RECEIVED STOP", {"TELEGRAM": [("PAYMENT RECEIVED", "PAIEMENT RECU")]}),
                         "PAIEMENT RECU STOP")

    def test_data_rules(self):
        import sqlite3
        for bad in ["d’un", "a b", "é"]:   # curly quote, non-breaking space, not NFC
            c = sqlite3.connect(":memory:")
            c.execute("CREATE TABLE person (name TEXT)")
            c.execute("INSERT INTO person VALUES (?)", (bad,))
            with self.assertRaises(AssertionError):
                g.check_data(c, "fr")
        c = sqlite3.connect(":memory:")
        c.execute("CREATE TABLE telegram (text TEXT)")
        c.execute("INSERT INTO telegram VALUES ('Paiement recu')")
        with self.assertRaisesRegex(AssertionError, "upper-case"):
            g.check_data(c, "fr")
        c.execute("UPDATE telegram SET text = 'PAIEMENT REÇU'")
        with self.assertRaisesRegex(AssertionError, "upper-case"):
            g.check_data(c, "fr")

    def test_a_like_trap_that_matches_nothing_fails(self):
        conn, V = built(1912)
        P = plot.localised("en", {"LIKE": {"%sapphire%": "%saphir%"}})
        with self.assertRaisesRegex(AssertionError, "matches nothing"):
            g.check_like_traps(conn, V, P)

    def test_like_sweep_finds_a_lone_answer_row(self):
        conn, V = built(1912)
        P = plot.localised()
        P.CHAPTERS[0]["story"] += " Expensive."   # only the Ritz report says it
        with self.assertRaisesRegex(AssertionError, "expensive"):
            g.check_like_sweep(conn, V, P)
        g.check_like_sweep(conn, V, P, {(1, "expensive")})

    def test_names_keep_the_surname_rule_and_walkthroughs_salt_by_language(self):
        V = built(1912)[1]
        ch = [c for c in plot.CHAPTERS if "name" in c["answer_form"] and " " in g.normalise(str(V[c["answer_key"]]))][0]
        P = plot.localised("en", {"TEXT": {ch["n"]: {"answer_form": "le nom de la personne"}}})
        js = g.chapters_json(V, "learn", P)["chapters"][ch["n"] - 1]
        self.assertEqual(len(js["answer_sha256"]), 2)   # the surname alone, though the form is French
        box_en = g.howto_box({"x": 1}, ["a"], 1912, 3)
        self.assertEqual(box_en, g.howto_box({"x": 1}, ["a"], 1912, 3, "en"))
        self.assertNotEqual(box_en["salts"], g.howto_box({"x": 1}, ["a"], 1912, 3, "fr")["salts"])

    def test_part2_accepts_the_english_code_on_every_language(self):
        V = built(1912)[1]
        out = g.chapters_json(V, "learn", plot.localised("en"), "STOP OUBLIEZ LE BRUIT")
        en = g.chapters_json(V)["part2_code_sha256"]
        self.assertEqual(out["part2_code_sha256"][:2], en)
        self.assertIn(g.sha("oubliez le bruit"), out["part2_code_sha256"])

    def test_stop_words_are_the_same_in_both_normalisers(self):
        js = open("site/shared.js").read()
        body = js[js.index("STOP_WORDS = new Set(["):js.index("]);", js.index("STOP_WORDS = new Set(["))]
        self.assertEqual(set(re.findall(r'"([a-z]+)"', body)), plot.STOP_WORDS)

    def test_dates_in_three_languages_and_never_the_eve(self):
        V = built(1912)[1]
        ok = set(g.date_forms(V["theft_date"]))
        for w in ["samedi 18 mai 1912", "la nuit du 18", "Sábado 18 de mayo de 1912", "el 18 de mayo", "18 de mayo de 1912"]:
            self.assertIn(g.normalise(w), ok, w)
        for w in ["vendredi 17 mai", "la nuit du 17", "viernes 17 de mayo", "la noche del 17"]:
            self.assertNotIn(g.normalise(w), ok, w)

    def test_a_language_without_database_text_plays_the_english_database(self):
        import tempfile
        conn, V = built(1912)
        ov = {k: v for k, v in english_overlay().items() if k not in ("DISCOVERY", "SQL_LABELS", "LIKE")}   # P3's shape
        lconn, P, out = g.build_lang(conn, V, "fr", ov, None)
        self.assertEqual(out["db"], "../mystery")
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "fr"))
            open(os.path.join(d, "fr", "mystery.sqlite"), "w").close()   # a stale copy goes
            g.write_lang(lconn, out, "fr", d)
            self.assertEqual(sorted(os.listdir(os.path.join(d, "fr"))), ["chapters.json"])

    def test_bakery_words_keep_rows_and_numbers(self):
        import bakery
        self.assertEqual(bakery.values("en"), {})
        en, xx = bakery.conn(), bakery.conn({"pastry": "patisserie", "bread": "pain"})
        for t in ["customer", "product", "staff", "orders", "order_item", "refund", "staff_leave"]:
            a, b = en.execute("SELECT * FROM %s ORDER BY 1" % t).fetchall(), xx.execute("SELECT * FROM %s ORDER BY 1" % t).fetchall()
            self.assertEqual(len(a), len(b))
            self.assertEqual([[v for v in r if not isinstance(v, str)] for r in a], [[v for v in r if not isinstance(v, str)] for r in b])
        self.assertEqual(xx.execute("SELECT COUNT(*) FROM product WHERE category = 'patisserie'").fetchone(),
                         en.execute("SELECT COUNT(*) FROM product WHERE category = 'pastry'").fetchone())


def overlays():
    """Every translated plot (plot_<lang>.py present): (lang, overlay module, plot.localised)."""
    return [(l, g.language(l)[0], plot.localised(l, g.language(l)[0])) for l in g.LANGS[1:] if g.language(l)]


def runs(s):
    """A text's markup shape: bold runs, italic runs, placeholders, paragraphs, table lines."""
    return dict(bold=s.count("**"), italic=s.replace("**", "").count("*"), vars=sorted(re.findall(r"\{\w+\}", s)),
                paras=s.count("\n\n"), table=len(re.findall(r"(?m)^\|", s)))


class Misses(unittest.TestCase):
    """Replies to likely wrong answers (plot.MISSES, owner 2026-12-08): hashes only, never an accepted answer, and no
    reply hands out an answer, a withheld fact or a planted value."""
    @classmethod
    def setUpClass(cls):
        cls.conn, cls.V = built(1912)
        cls.langs = [("en", plot.localised(), cls.conn)]
        for lang in g.LANGS[1:]:
            lconn, P, _ = g.build_lang(cls.conn, cls.V, lang, *g.language(lang))
            cls.langs.append((lang, P, lconn))

    def test_shape_and_ids(self):
        for k, ms in plot.MISSES.items():
            ids = [m["id"] for m in ms]
            self.assertEqual(len(ids), len(set(ids)), k)
            for m in ms:
                self.assertRegex(m["id"], r"^[a-z_]+$")
                self.assertEqual(len({"query", "values"} & set(m)), 1, m["id"])
                self.assertNotIn("LIMIT", m.get("query", ""), "a tie would hash one row of several")
                self.assertTrue(m["reply"].isascii() and len(m["reply"]) <= 160 and "clerk" in m["reply"], m["id"])
                self.assertNotRegex(m["reply"].lower(), r"close|the other one|\b(one|two|three|four|five|six|seven) (others|left|remain)", m["id"])
        self.assertEqual([g.shape(self.V, ch) for ch in plot.CHAPTERS],
                         "number name other other name number number name other name number name".split())   # a plate, a trunk, an address: other

    def test_hashes_never_meet_an_accepted_answer_and_values_stay_out_of_the_file(self):
        for lang, P, conn in self.langs:
            js = g.chapters_json(self.V, "learn", P, conn=conn)
            raw = json.dumps(js, ensure_ascii=False)
            code = set(js["part2_code_sha256"])
            for ch, c in zip(P.CHAPTERS, js["chapters"]):
                for q, src in [(c, ch)] + ([(c["step1"], ch["step1"])] if "step1" in c else []):
                    m = q["misses"]
                    self.assertEqual(m["ids"], [x["id"] for x in src["misses"]])
                    self.assertEqual(sorted(set(m["sha256"].values())), list(range(len(m["ids"]))), "%s %d: every miss matches something" % (lang, ch["n"]))
                    self.assertFalse(set(m["sha256"]) & (set(q["answer_sha256"]) | set(c["answer_sha256"]) | set(q.get("eve_sha256", [])) | code), (lang, ch["n"]))
                self.assertNotIn("misses", json.dumps(c["howto"]))
            self.assertNotRegex(raw, r'"(query|values)"')   # no miss query or value ships, only hashes and replies
        self.assertNotIn("misses", json.dumps(g.chapters_json(built(7)[1], mode="compete")))   # learn only
        self.assertNotIn("shape", json.dumps(g.chapters_json(self.V)["chapters"][0]))   # and only with the database at hand

    def test_a_miss_that_matches_nothing_or_too_much_fails_the_build(self):
        ch = dict(n=2, misses=[dict(id="gone", query="SELECT guest_name FROM hotel_register WHERE floor = 99", reply="x")])
        with self.assertRaisesRegex(AssertionError, "matches nothing"):
            g.miss_hashes(self.conn, self.V, ch, [], True)
        ch["misses"][0]["query"] = "SELECT guest_name FROM hotel_register"
        with self.assertRaisesRegex(AssertionError, "matches \\d+ values"):
            g.miss_hashes(self.conn, self.V, ch, [], True)
        ch["misses"][0] = dict(id="answer", values=["{neighbour}"], reply="x")   # only the answer itself: nothing of its own
        with self.assertRaisesRegex(AssertionError, "matches nothing"):
            g.miss_hashes(self.conn, self.V, ch, g.answer_forms(self.V["neighbour"], True), True)
        ok = g.miss_hashes(self.conn, self.V, dict(n=2, misses=[dict(id="a", values=["Mr. Han Solo"], reply="x"), dict(id="b", values=["Mr. Han Solo", "Mlle Cosette"], reply="y")]), [], True)
        self.assertEqual(sorted(ok["sha256"].values()), [0, 0, 1, 1], "a value belongs to the first miss that yields it")

    def test_date_short_is_short_and_within_date_forms(self):
        short = g.date_short(19120519)
        self.assertLess(len(short), 45)
        self.assertLessEqual(set(short), set(g.date_forms(19120519)))
        for w in ["19120519", "1912-05-19", "19/05/1912", "19 May 1912", "19", "le 19 mai", "19 de mayo de 1912"]:
            self.assertIn(g.normalise(w), short, w)

    def test_no_reply_gives_an_answer_a_withheld_fact_or_a_planted_value(self):
        V = self.V
        needles = lambda ch: [n.format(**V).lower() for d in ch.get("discovery", []) for n in ([d["must_contain"]] if isinstance(d.get("must_contain"), str) else d.get("must_contain", []))]
        planted = {str(x).lower() for v in V.values() for x in (v if isinstance(v, (list, tuple)) else [v]) if len(str(x)) >= 3}
        answers = {f for ch in plot.CHAPTERS for f in g.answer_forms(V[ch["answer_key"]], g.is_name(ch))} | set(g.date_short(V["theft_date"])) - {"18"}
        for lang, P, conn in self.langs:
            js = g.chapters_json(V, "learn", P, conn=conn)["chapters"]
            for ch, c in zip(P.CHAPTERS, js):
                for q in [ch] + ([ch["step1"]] if "step1" in ch else []):
                    for m in q["misses"]:
                        low, words = m["reply"].lower(), " %s " % g.normalise(m["reply"])
                        for n in {x for later in P.CHAPTERS[ch["n"] - 1:] for x in needles(later)} | planted:   # this chapter's withheld facts and later ones
                            self.assertNotIn(n, low, "%s chapter %d %s" % (lang, ch["n"], m["id"]))
                        for a in answers:
                            self.assertNotIn(" %s " % a, words, "%s chapter %d %s names an answer" % (lang, ch["n"], m["id"]))
                        self.assertNotRegex(m["reply"], r"\d", "%s chapter %d %s: no number in a reply" % (lang, ch["n"], m["id"]))
            self.assertEqual({k: [m["id"] for m in ms] for k, ms in plot.MISSES.items()},
                             {**{c["n"]: c["misses"]["ids"] for c in js}, "1step": js[0]["step1"]["misses"]["ids"]}, lang)


class Translated(unittest.TestCase):
    """The English story rules, run over each plot_<lang>.py (P3: the database, discovery needles and SQL stay English)."""
    @classmethod
    def setUpClass(cls):
        cls.conn, cls.V = built(1912)
        cls.langs = overlays()

    def test_builds_over_the_english_database_with_every_self_check(self):
        for lang, ov, P in self.langs:
            with self.subTest(lang):
                dbmap = g.language(lang)[1]
                _, _, out = g.build_lang(self.conn, self.V, lang, ov, dbmap)   # solutions, traps, LIKE sweep on the translated stories
                self.assertEqual(out["lang"], lang)
                if dbmap is None:
                    self.assertEqual(out["db"], "../mystery")

    def test_keeps_the_markup_placeholders_and_structure(self):
        en = plot.localised()
        for lang, ov, P in self.langs:
            for a, b in zip(en.CHAPTERS, P.CHAPTERS):
                self.assertLessEqual(set(ov.TEXT[a["n"]]), set(plot.LEARN_TEXT) | {"construct"}, "%s TEXT[%d]: compete stays English" % (lang, a["n"]))
                # the Hint's tool: SQL keywords stay, a word in English is translated (review R7-1, "Self-join")
                self.assertTrue(b["construct"] != a["construct"] or a["construct"].split()[0].isupper(), (lang, a["n"], b["construct"]))
                for k in plot.LEARN_TEXT + ["where", "board"] + ["explain"] * bool(a.get("explain")):
                    self.assertEqual(runs(b[k]), runs(a[k]), "%s chapter %d %s" % (lang, a["n"], k))
                    b[k].format(**self.V)
                self.assertTrue(3 <= len(b["howto"]) <= 6, (lang, a["n"]))
                for s in b["howto"]:
                    self.assertEqual(runs(s)["vars"], [], (lang, a["n"], "howto steps are prose, not placeholders"))
                if "step1" in a:
                    for k in ["objective", "answer_form", "board", "where"]:
                        self.assertEqual(runs(b["step1"][k]), runs(a["step1"][k]), "%s step 1 %s" % (lang, k))
                tel = b["telegram"].format(**self.V)
                self.assertTrue(tel == tel.upper() and tel.isascii(), "%s chapter %d telegram: upper-case ASCII" % (lang, a["n"]))
            for k in en.ENDINGS:
                self.assertEqual(runs(P.ENDINGS[k]), runs(en.ENDINGS[k]), "%s ending %s" % (lang, k))
            self.assertEqual(set(P.WRONG_SUSPECTS), set(en.WRONG_SUSPECTS), lang + ": keys stay the English normalised names")
            for a, b in zip(en.CAST, P.CAST):
                self.assertEqual([n for n, _ in b["notes"]], [n for n, _ in a["notes"]], "%s %s: notes by the same chapters" % (lang, a["name"]))
            for s in [x for ch in P.CHAPTERS for x in [ch["story"], ch["objective"], ch["telegram"], ch["where"]] + ch["howto"]] + list(P.ENDINGS.values()):
                self.assertTrue(__import__("unicodedata").is_normalized("NFC", s) and " " not in s and not set(g.CURLY) & set(s), lang + " NFC, no NBSP or curly quote: " + s[:60])

    def test_no_story_quotes_an_earlier_answer(self):
        answers = [g.normalise(str(self.V[ch["answer_key"]])) for ch in plot.CHAPTERS]
        for lang, ov, P in self.langs:
            for i, ch in enumerate(g.chapters_json(self.V, "learn", P)["chapters"]):
                text = g.normalise(ch["story"] + " " + ch["objective"])
                for a in answers[:i]:
                    for needle in {a, a.split()[-1]}:
                        self.assertNotIn(" %s " % needle, " %s " % text, "%s chapter %d quotes %r" % (lang, ch["n"], needle))
                for k in ("title", "story", "objective", "telegram"):
                    for t in ("02:05", "03:10"):
                        self.assertNotIn(t, ch[k], (lang, ch["n"], k))
            seven = P.CHAPTERS[6]
            for k in ("story", "objective", "title"):
                self.assertNotRegex(seven[k], r"(^|[\s'\"(])R\.", "%s chapter 7 %s: the letter is on Ortega's card only" % (lang, k))

    def test_suspect_notes_where_and_howto_keep_their_secrets(self):
        V = self.V
        needles = lambda ch: [n.format(**V).lower() for d in ch.get("discovery", []) for n in ([d["must_contain"]] if isinstance(d.get("must_contain"), str) else d.get("must_contain", []))]
        planted = {str(x) for v in V.values() for x in (v if isinstance(v, (list, tuple)) else [v]) if len(str(x)) >= 3}
        answers = [f for ch in plot.CHAPTERS for f in g.answer_forms(V[ch["answer_key"]], g.is_name(ch))]
        for lang, ov, P in self.langs:
            chapters = {ch["n"]: ch for ch in P.CHAPTERS}
            for s in P.CAST:
                named = chapters[s["meet"]]["story"].format(**V)
                if V[chapters[s["meet"] - 1]["answer_key"]] == s["name"]:
                    named += s["name"]
                self.assertIn(s["name"].split()[-1], named, "%s: %s is met in chapter %d, whose story names them" % (lang, s["name"], s["meet"]))
                for n, text in s["notes"]:
                    for needle in needles(chapters[n]) + [str(V[chapters[n]["answer_key"]]).lower()]:
                        self.assertNotIn(needle, text.lower(), "%s %s note %d" % (lang, s["name"], n))
            seen = set()
            for ch in P.CHAPTERS:
                seen.update(ch["tables"])
                for text in [ch["where"]] + ([ch["step1"]["where"]] if "step1" in ch else []):
                    for t in re.findall(r"`([^`]*)`", text):
                        self.assertIn(t, seen, "%s where %d names %s" % (lang, ch["n"], t))
                    for later in P.CHAPTERS[ch["n"] - 1:]:
                        for needle in needles(later) + [str(V[later["answer_key"]]).lower()]:
                            self.assertNotIn(needle, text.lower(), "%s where %d" % (lang, ch["n"]))
                story = ch["story"].format(**V).lower()
                for s in ch["howto"]:
                    words = " %s " % g.normalise(s)
                    for a in answers:
                        self.assertNotIn(" %s " % a, words, "%s chapter %d step names an answer" % (lang, ch["n"]))
                    for p in planted:
                        if p.lower() not in story:
                            self.assertNotIn(p.lower(), s.lower(), "%s chapter %d step names %r" % (lang, ch["n"], p))


if __name__ == "__main__":
    unittest.main()
