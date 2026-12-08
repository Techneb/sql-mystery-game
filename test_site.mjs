import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { normalise, sha256, teamKey, fmtTime, resultsLink } from "./site/shared.js";
import { freshState, migrateSave, currentChapter, part1Done, awaitingCode, competeDone, storageKey, partStats, visibleTables, unseenBadges, stepOn, answerVerdict, missOf, shapeMiss } from "./site/state.js";
import { competeStats, eventPayload, clockStart, clockMs, watchOn, judgeWrong, TAUNTS, legendEntries, PENALTY, duration, recordQuery, queryMilestone, chapterLeave, lateFinish, REFUSALS, resetMessage, FIRST_QUERY, starterSql, scanRun, solveRoute, winningQuery, EVE_REPLY, SHAPE_REPLY, wrongReply } from "./site/app.js";
import { mastheadChapterHtml, crackedHtml, objectiveHtml, currentObjectiveHtml, boardCardsHtml, whereOpened } from "./site/board.js";
import { renderResults, ROW_CAP, LONG_CELL, pushHistory, highlightSql, formatSql, cartesian, SQL_KEYWORDS, strictHtml, sqliteHelp, errorHtml, dateArithmeticNote, suggestSql, SUGGEST_FUNCS, SUGGEST_KEYWORDS, SUGGEST_MAX, runSql, runHtml, columns, blankLiterals, straightQuotes } from "./site/terminal.js";
import { strictCheck, SQLITE_FUNCS, toSqlite, ilike, ymd } from "./site/strict.js";
import { detectBadges, BADGES, rank, FILM_LINES, seenFilms, eggText, EGG_ROWS, replayPart } from "./site/badges.js";
import { metSuspects, foundSuspects, suspectsOn, boardSuspects, cardPicture } from "./site/suspects.js";
import { richText, themeButtonHtml, erdButtonHtml, calloutLeft, showCallouts, offScreen, trapTarget } from "./site/ui.js";
import { track, GA_ID, consentDefaults, CONSENT_REGIONS, ADS_ON, ADS_CLIENT, AD_SLOT, adSlotHtml, adOutcome, AD_WAIT_MS, europeanZone, cmpLive, consentPath, googleStats, CMP_WAIT_MS, firstTime, trackOnce, useFeature, queryFail, QUERY_FAILS } from "./site/stats.js";
import * as onb from "./site/onboarding.js";
import { shareText, shareLinks, shareHtml, SHARE_URL } from "./site/endings.js";
import { execFileSync } from "node:child_process";
import * as shared from "./site/shared.js";
import { levelId } from "./site/learn/exercises.js";
import { openHowto, howtoHtml } from "./site/howto.js";

const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8"));

test("normalise matches the generator's fixture", () => {
  for (const [raw, want] of data.normalise_fixture) assert.equal(normalise(raw), want, raw);
});

test("normalise: a lone letter glues to its digits, honorifics and labels go, a trailing STOP goes, leading zeros go", () => {
  for (const s of ["B-3", "B 3", "B3"]) assert.equal(normalise(s), "b3", s);
  for (const [s, want] of [["B 12", "b12"], ["7 B X", "7 b x"], ["B 7a", "b 7a"], ["A7 12", "a7 12"], ["7a 12", "7a 12"], ["007", "7"], ["12 B 3", "12 b3"]])
    assert.equal(normalise(s), want, s);   // only a lone letter before an all-digit token glues; only all-digit answers join
  assert.equal(normalise("room 305"), "305");
  assert.equal(normalise("0305"), "305");
  assert.equal(normalise("0"), "0");
  assert.equal(normalise("M. Dupont"), "dupont");
  assert.equal(normalise("Monsieur Dupont"), "dupont");
  assert.equal(normalise("Countess Smith"), "smith");
  assert.equal(normalise("wire 12 STOP"), "12");
  assert.equal(normalise("stop reading the noise stop"), "stop reading noise");
  assert.equal(normalise("stop"), "stop", "a lone STOP is the answer, not punctuation");
});

test("answer hashes are lists; the Part II code has more than one accepted spelling", () => {
  for (const ch of data.chapters) assert.ok(Array.isArray(ch.answer_sha256) && ch.answer_sha256.length >= 1, "chapter " + ch.n);
  assert.ok(Array.isArray(data.part2_code_sha256) && data.part2_code_sha256.length >= 2);
});

test("sha256 of a normalised answer is 64 hex chars", async () => {
  const h = await sha256(normalise("Lord Ashcombe"));
  assert.match(h, /^[0-9a-f]{64}$/);
});

test("chapter progression gates Part II on the code", () => {
  const s = freshState();
  assert.equal(currentChapter(s, data.chapters).n, 1);
  s.solved = [1, 2, 3, 4, 5, 6, 7, 8];
  assert.equal(currentChapter(s, data.chapters).n, 8);
  assert.ok(part1Done(s) && awaitingCode(s));
  s.part2 = true;
  assert.equal(currentChapter(s, data.chapters).n, 9);
  s.solved.push(9, 10, 11, 12);
  assert.equal(currentChapter(s, data.chapters).n, 12);
});

test("renderResults caps rows and escapes", () => {
  const values = Array.from({ length: 250 }, (_, i) => [i, "<b>"]);
  const html = renderResults({ columns: ["id", "t"], values });
  assert.equal((html.match(/<tr>/g) || []).length, ROW_CAP + 1);
  assert.match(html, /50 more rows/);
  assert.match(html, /&lt;b&gt;/);
  assert.match(renderResults(null), /No rows/);
  assert.match(renderResults({ columns: ["x"], values: [[null]] }), /NULL/);
});

test("history keeps 20, newest first, no consecutive duplicates", () => {
  const s = freshState();
  for (let i = 0; i < 25; i++) pushHistory(s, "q" + i);
  pushHistory(s, "q24");
  assert.equal(s.history.length, 20);
  assert.equal(s.history[0], "q24");
});

test("a wrong answer the plot foresaw gets its own reply: eve, then miss, then shape, then suspect, then default", async () => {
  const h = x => sha256(normalise(x));
  for (const dir of ["", "fr/", "es/"]) {
    const d = JSON.parse(fs.readFileSync("site/" + dir + "chapters.json", "utf8"));
    const [c1, c2, c3, c6] = [0, 1, 2, 5].map(i => d.chapters[i]);
    const fresh = freshState(), at = n => ({ ...fresh, step1: "18", solved: [...Array(n - 1).keys()].map(i => i + 1) });
    // chapter II: the victim is a miss (surname alone too), before her suspects line or a default
    const victim = missOf(await h("Comtesse de Cagliostro"), c2, at(2));
    assert.equal(victim.id, "victim", dir);
    assert.equal(victim.reply, c2.misses.replies[c2.misses.ids.indexOf("victim")]);
    assert.equal(missOf(await h("Mr. Han Solo"), c2, at(2)).id, "no_night");
    assert.equal(missOf(await h("Solo"), c2, at(2)).id, "no_night", "the surname alone, as for the answer");
    assert.equal(missOf(await h("Raul Ortega"), c2, at(2)).id, "same_night");
    assert.equal(wrongReply("wrong", await h("Raul Ortega"), "raul ortega", c2, d, at(2), ["raul ortega"]).kind, "same_night", "the miss before the suspect's line");
    assert.equal(missOf(await h("nobody at all"), c2, at(2)), null);
    assert.equal(missOf(c2.answer_sha256[0], c2, at(2)), null, "the answer is never a miss");
    // chapter I: step 1 reads the step's misses, step 2 the chapter's
    assert.equal(missOf(await h("19 May 1912"), c1, fresh).id, "decoy_date");
    assert.equal(missOf(await h("02:10"), c1, fresh).id, "hour");
    assert.equal(missOf(await h("18 May 1912"), c1, fresh), null, "the date is the answer at step 1");
    assert.equal(missOf(await h("18 May 1912"), c1, at(1)).id, "date_again");
    assert.equal(missOf(await h("19 May 1912"), c1, at(1)), null);
    assert.deepEqual(wrongReply("eve", await h("17 May 1912"), "x", c1, d, fresh, []), { text: EVE_REPLY, kind: null }, "the eve keeps its line");
    // shape: the same line for any number or any name, never at the date step, a plate chapter has none
    assert.equal(shapeMiss("214", c2, at(2)), "number");
    assert.equal(shapeMiss("2 14", c2, at(2)), "number");
    assert.equal(shapeMiss("suite214b", c2, at(2)), null);
    assert.equal(shapeMiss("afternoon", c6, at(6)), "name");
    assert.equal(shapeMiss("a7", c6, at(6)), null);
    assert.equal(shapeMiss("montmartre", c3, at(3)), null, "a plate is neither");
    assert.equal(shapeMiss("nobody", c1, fresh), null, "the date step has no shape");
    assert.equal(shapeMiss("nobody", c1, at(1)), "name");
    const any = wrongReply("wrong", await h("999"), "999", c2, d, at(2), []);
    assert.deepEqual(any, { text: SHAPE_REPLY.number, kind: "shape_number" });
    assert.deepEqual(wrongReply("wrong", await h("212"), "212", c2, d, at(2), []), any, "the right suite gets what any number gets");
    assert.deepEqual(wrongReply("wrong", await h("paul sernine"), "paul sernine", c6, d, at(6), ["paul sernine"]).kind, "shape_name", "shape before a suspect's line");
    assert.deepEqual(wrongReply("wrong", await h("zz top"), "zz top", c2, d, at(2), []), { text: d.wrong_default[0], kind: null });
    for (const c of d.chapters) for (const q of [c, c.step1].filter(Boolean)) {
      assert.ok(q.misses.ids.every(id => /^[a-z_]+$/.test(id)) && q.misses.replies.length === q.misses.ids.length, dir + c.n);
      assert.ok(Object.keys(q.misses.sha256).every(k => /^[0-9a-f]{64}$/.test(k)), "hashes only");
    }
  }
  const season = { n: 2, answer_sha256: ["x"] };   // a compete file: no misses, no shape
  assert.equal(missOf("y", season, { ...freshState(), mode: "compete" }), null);
  assert.equal(shapeMiss("214", season, { ...freshState(), mode: "compete" }), null);
  const src = fs.readFileSync("site/app.js", "utf8");
  assert.match(src, /trackOnce\("miss:" \+ ch\.n \+ ":" \+ reply\.kind, "answer_miss", \{ chapter: ch\.n, mode: state\.mode, kind: reply\.kind \}\)/, "GA gets the slug, never the typed text");
  assert.ok(!/answer_miss[^\n]*\b(norm|raw)\b/.test(src));
});

test("wrong answers get suspect-specific or rotating default replies", () => {
  const s = freshState();
  assert.equal(judgeWrong("paul sernine", data, s), data.wrong_suspects["paul sernine"]);
  assert.equal(judgeWrong("paul sernine", data, s, ["paul sernine"]), data.wrong_suspects["paul sernine"]);
  assert.equal(judgeWrong("paul sernine", data, s, []), data.wrong_default[0], "an unmet suspect's alibi stays hidden");
  assert.equal(judgeWrong("constructor", data, s), data.wrong_default[0], "own keys only");
  s.wrongStreak = 0; const a = judgeWrong("nobody", data, s);
  s.wrongStreak = 1; const b = judgeWrong("nobody", data, s);
  assert.notEqual(a, b);
  // R1-5: Lupin and Ganimard always, by surname too; Grey only from chapter X; a cast surname once met
  for (const n of ["arsene lupin", "lupin", "ganimard"]) assert.notEqual(judgeWrong(n, data, s, []), data.wrong_default[s.wrongStreak % 3], n);
  assert.equal(judgeWrong("lupin", data, s, []), data.wrong_suspects["arsene lupin"]);
  assert.equal(judgeWrong("grey", data, s, []), data.wrong_default[s.wrongStreak % 3], "no Mr. Grey before chapter X");
  assert.equal(judgeWrong("grey", data, { ...s, solved: [1, 2, 3, 4, 5, 6, 7, 8, 9] }, []), data.wrong_suspects.grey);
  assert.equal(judgeWrong(normalise("Senor Ortega"), data, s, ["raul ortega"]), data.wrong_suspects["raul ortega"]);
  assert.equal(judgeWrong(normalise("Senor Ortega"), data, s, []), data.wrong_default[s.wrongStreak % 3]);
  assert.equal(TAUNTS.length, 3);
  for (const t of TAUNTS) assert.match(t, /STOP/);
});

test("tables are revealed chapter by chapter", () => {
  const s = freshState();
  assert.deepEqual([...visibleTables(data.chapters, s)].sort(), ["interview", "police_report"]);
  s.solved = [1, 2];
  assert.deepEqual([...visibleTables(data.chapters, s)].sort(), ["cab_ride", "hotel_register", "interview", "police_report", "suite"]);
  s.solved = [1, 2, 3, 4, 5, 6, 7, 8];
  assert.ok(!visibleTables(data.chapters, s).has("train_ticket"));
  s.part2 = true;
  assert.ok(visibleTables(data.chapters, s).has("train_ticket"));
});

test("the schema legend lists only what the visible schema shows", () => {
  const sorted = v => [...legendEntries(v)].sort();
  assert.deepEqual(sorted({ fk: false, cards: [] }), ["pk"]);   // chapter 1: two tables, no link
  assert.deepEqual(sorted({ fk: true, cards: [["1", "N"]] }), ["fk", "many", "pk"]);
  assert.deepEqual(sorted({ fk: true, cards: [["1", "1"]] }), ["fk", "one", "pk"]);
  assert.deepEqual(sorted({ fk: true, cards: [["N", "1"], ["1", "1"]] }), ["fk", "many", "one", "pk"]);
});

const base = () => ({ event: "query", sql: "", rows: 0, error: false, chapter: 1, state: freshState(),
                      cols: 0, allTables: ["person", "cab_ride", "police_report", "lift_log"], revealed: new Set(["police_report"]), norm: "", text: "", lines: 1, hour: 12, elapsed: 600000 });

test("badges fire on the right query shapes and only once", () => {
  const q = (s, cols = 7) => ({ ...base(), sql: s, rows: 3, cols });
  const names = ctx => detectBadges(ctx, []).map(b => b.name);
  assert.deepEqual(names(q("SELECT * FROM person")), ["Tourist", "Trespasser"]);
  assert.ok(names(q("SELECT * FROM police_report", 6)).length === 0, "six columns is not a tour");
  assert.ok(!names(q("SELECT id, suite, floor, price, checkin, checkout, guest_name FROM person")).includes("Tourist"), "naming them is the cure");
  assert.ok(names(q("SELECT a.id FROM a JOIN b ON a.x = b.y")).includes("First JOIN"));
  assert.ok(names(q("SELECT 1 FROM a JOIN b ON 1 JOIN c ON 1")).includes("Three's a Crowd"));
  assert.ok(names(q("SELECT x FROM t GROUP BY x HAVING COUNT(*) > 1")).includes("Early HAVING"));
  assert.ok(names(q("SELECT RANK() OVER (ORDER BY x) FROM t")).includes("Window Shopper"));
  assert.ok(names(q("SELECT * FROM sqlite_master")).includes("Archivist"));
  assert.ok(!names(q("SELECT * FROM sqlite_master")).includes("Trespasser"));
  assert.ok(!names(q("WITH ev AS (SELECT 1 AS x) SELECT x FROM ev")).includes("Trespasser"), "a CTE name is not a table");
  assert.ok(names(q("SELECT * FROM lift_log")).includes("Trespasser"));
  assert.ok(names({ ...base(), sql: "x", rows: 1 }).includes("Needle"));
  assert.ok(names({ ...base(), sql: "x", rows: 500 }).includes("Haystack"));
  assert.ok(names({ ...base(), event: "answer", norm: "paul sernine" }).includes("Anagram"));
  const one = { ...freshState(), queries: { 1: 1 } };
  assert.ok(names({ ...base(), event: "solve", lines: 2, state: one, chapter: 1 }).includes("Haiku"));
  assert.ok(!names({ ...base(), event: "solve", lines: 2 }).includes("Haiku"), "a guess is not a haiku");
  assert.ok(!names({ ...base(), event: "solve", elapsed: 1000 }).includes("Speed Reader"), "a fast guess is not reading");
  assert.deepEqual(detectBadges(q("SELECT * FROM person"), ["Tourist", "Trespasser"]), []);
  assert.equal(BADGES.length, 38);
  assert.deepEqual(names({ event: "theme" }), ["Lamplighter"]);
});

test("rank thresholds", () => {
  assert.equal(rank(21), "Ganimard himself", "the shortest path of solution.sql, chapters 1-8");
  assert.equal(rank(30), "Ganimard himself");
  assert.equal(rank(31), "Chief Inspector");
  assert.equal(rank(80), "Chief Inspector");
  assert.equal(rank(81), "Inspector");
  assert.equal(rank(130), "Inspector");
  assert.equal(rank(131), "Constable");
  const s = freshState(); s.queries = { 1: 5, 2: 7, 9: 100 };
  assert.deepEqual(partStats(s, 1, 8), { queries: 12 });
  s.queries[8] = 3;
  assert.deepEqual(partStats(s, 1, 8), { queries: 15 }, "the last chapter counts");
});

test("compete mode runs Part I only and never asks for the Part II code", () => {
  const s = { ...freshState(), mode: "compete", season: 7, team: "Alpha" };
  assert.equal(currentChapter(s, data.chapters).n, 1);
  assert.ok(!competeDone(s));
  s.solved = [1, 2, 3, 4, 5, 6, 7, 8];
  assert.equal(currentChapter(s, data.chapters).n, 8);
  assert.ok(part1Done(s) && competeDone(s) && !awaitingCode(s));
  const learn = { ...freshState(), solved: [1, 2, 3, 4, 5, 6, 7, 8] };
  assert.ok(awaitingCode(learn) && !competeDone(learn));
  assert.equal(storageKey("compete"), "ritz.compete");
  assert.equal(storageKey("learn"), "ritz.learn");
  assert.notEqual(storageKey("compete"), storageKey("learn"));
});

test("compete events carry the Part I totals the leaderboard scores", () => {
  const s = { ...freshState(), mode: "compete", season: "s7", team: "Alpha", solved: [1, 2, 3], startedAt: 400,
              queries: { 1: 4, 2: 6, 3: 5, 9: 100 }, wrong: { 1: 2, 3: 1, 11: 9 } };
  assert.deepEqual(competeStats(s), { queries: 15, wrong: 3 });
  assert.deepEqual(eventPayload(s, "progress", 3, 1000),
    { event: "progress", team: "Alpha", season: "s7", chapter: 3, wrong: 3, queries: 15, clientAt: 1000, elapsedMs: 600 });
  const f = { ...s, solved: [1, 2, 3, 4, 5, 6, 7, 8], startedAt: 5000, finishedAt: 65000 };
  assert.equal(eventPayload(f, "finish", 8, 70000).elapsedMs, 60000, "the finish carries the browser's own elapsed time");
  assert.equal(eventPayload(s, "progress", 0).chapter, 3, "chapter defaults to the number solved");
  assert.equal(fmtTime(0), "00:00");
  assert.equal(fmtTime(4000), "00:04");
  assert.equal(fmtTime(124000), "02:04");
  assert.equal(fmtTime(3600000), "60:00");
  assert.equal(fmtTime(-500), "00:00");
});

test("pseudos fold to one key per player, whatever the case or width", () => {
  assert.equal(teamKey(" Alice "), "alice");
  assert.equal(teamKey("\uFF21lice"), "alice", "look-alikes fold to the same key");
  assert.equal(PENALTY.wrong, 10, "the default until a season record sets it");
});

test("clockMs runs, then freezes at the finish or when the session closed", () => {
  const s = { ...freshState(), startedAt: 1000 };
  assert.equal(clockMs(s, 61000), 60000, "running");
  assert.equal(clockMs({ ...s, stoppedAt: 31000 }, 99000), 30000, "frozen when the session closed");
  assert.equal(clockMs({ ...s, finishedAt: 21000, stoppedAt: 31000 }, 99000), 20000, "a finish wins");
  assert.equal(clockMs({ ...s, finishedAt: 41000, stoppedAt: 31000 }, 99000), 30000, "a finish after the close stays at the close (R1-15)");
  assert.equal(lateFinish({ ...s, finishedAt: 41000, stoppedAt: 31000 }), true);
  assert.equal(lateFinish({ ...s, finishedAt: 21000, stoppedAt: 31000 }), false);
  assert.equal(lateFinish({ ...s, finishedAt: 21000, lateFinish: true }), true, "the backend refused the finish");
});
test("the outbox drops only the backend's own refusals (R1-14)", () => {
  const gs = fs.readFileSync("apps_script.gs", "utf8");
  for (const e of REFUSALS) assert.ok(gs.includes('"' + e + '"'), e);
  assert.ok(!REFUSALS.includes("busy, try again"), "busy is retried");
});
test("watchOn: the close poll runs in an open compete game until the finish or the close", () => {
  const s = { ...freshState(), mode: "compete" };
  assert.equal(watchOn(s, "b"), true, "open, not finished: poll");
  assert.equal(watchOn({ ...s, finishedAt: 5 }, "b"), false, "finished: stop");
  assert.equal(watchOn({ ...s, over: true }, "b"), false, "closed: stop");
  assert.equal(watchOn(s, ""), false, "no board: never");
  assert.equal(watchOn({ ...s, mode: "learn" }, "b"), false, "learn mode: never");
});
test("clockStart cancels the browser clock's offset with the server's now", () => {
  const meta = { openedAt: 1_000_000, now: 1_600_000 };          // the server says: opened 10 minutes ago
  assert.equal(clockStart(meta, 1_600_000), 1_000_000, "clocks agree");
  assert.equal(clockStart(meta, 1_900_000), 1_300_000, "a browser 5 minutes fast still reads 10 minutes elapsed");
  assert.equal(1_900_000 - clockStart(meta, 1_900_000), 600_000);
  assert.equal(clockStart({ openedAt: 1_000_000 }, 5), 1_000_000, "no now (an older backend): openedAt as is");
});

test("built season files carry an answer hash list per chapter and the normaliser fixture", { skip: !fs.existsSync("site/season-1.json") }, () => {
  const season = JSON.parse(fs.readFileSync("site/season-1.json", "utf8"));
  assert.equal(season.chapters.length, 8);
  for (const ch of season.chapters) assert.ok(ch.answer_sha256.length >= 1 && ch.answer_sha256.every(h => /^[0-9a-f]{64}$/.test(h)), "chapter " + ch.n);
  assert.deepEqual(season.normalise_fixture, data.normalise_fixture);
  assert.equal(season.hashes_sha256, undefined);
});

test("penalty durations read naturally in the compete note", () => {
  assert.equal(duration(120), "2 minutes");
  assert.equal(duration(60), "1 minute");
  assert.equal(duration(10), "10 seconds");
  assert.equal(duration(0), "0 seconds");
  assert.ok(!duration("<img src=x onerror=alert(1)>").includes("<"), "a season record is never markup (R1-13)");
});

test("terminal colouring: keywords, functions, names, strings, numbers, comments", () => {
  const h = highlightSql("SELECT count(*), name FROM person -- WHERE id = 1\nWHERE city = 'Paris' AND n > 42 /* x */");
  assert.match(h, /<span class="sql-kw">SELECT<\/span>/);
  assert.match(h, /<span class="sql-fn">count<\/span>/);
  assert.match(h, /<span class="sql-id">name<\/span>/);
  assert.match(h, /<span class="sql-com">-- WHERE id = 1<\/span>/, "a commented-out clause is one comment span");
  assert.match(h, /<span class="sql-str">'Paris'<\/span>/);
  assert.match(h, /<span class="sql-num">42<\/span>/);
  assert.match(h, /<span class="sql-com">\/\* x \*\/<\/span>/);
  assert.equal(highlightSql("a < b & c").replace(/<[^>]+>/g, ""), "a &lt; b &amp; c\n", "escaped, and nothing but the source text");
  assert.match(highlightSql("/* open"), /sql-com">\/\* open</, "an unclosed comment still colours to the end");
});

test("review badges: SQL skills, easter eggs, behaviour", () => {
  const q = (s, extra = {}) => detectBadges({ ...base(), sql: s, rows: 3, ...extra }, []).map(b => b.name);
  assert.ok(q("SELECT DISTINCT place FROM police_report").includes("Bouncer"));
  assert.ok(q("SELECT * FROM t WHERE id IN (SELECT id FROM u)").includes("Subpoena"));
  assert.ok(q("SELECT * FROM t WHERE x IS NULL").includes("Null and Void"));
  assert.ok(!q("SELECT * FROM t WHERE x IS NOT NULL").includes("Null and Void"));
  assert.ok(q("SELECT * FROM t WHERE name LIKE 'Dur%'").includes("Wildcard"));
  assert.ok(!q("SELECT * FROM t WHERE name LIKE 'Duroc'").includes("Wildcard"));
  assert.ok(q("SELECT 1 -- note").includes("Commentator"));
  assert.ok(q("SELECT * FROM t ORDER BY fare DESC LIMIT 1").includes("Top of the Class"));
  assert.ok(q("SELECT 1 WHERE 0", { rows: 0 }).includes("Ghost Hunter"));
  assert.ok(!q("SELEC", { rows: -1, error: true }).includes("Ghost Hunter"), "an error is not an empty result");
  assert.ok(q("SELECT *", { text: "monsieur proust reports a madeleine missing from his tea" }).includes("Madeleine"));
  assert.ok(!q("SELECT *", { text: "madeleine dupont" }).includes("Madeleine"), "the first name is not the pastry");
  for (const text of ["monsieur proust signale qu'une madeleine manque à son thé", "monsieur proust denuncia que falta una magdalena de su té"])
    assert.ok(q("SELECT *", { text }).includes("Madeleine"), "the French and Spanish lines earn it too");
  assert.ok(q("SELECT *", { text: "asked the doorman for rosebud" }).includes("Rosebud"));
  assert.ok(q("SELECT * FROM police_report WHERE date > 20000101").includes("Time Traveller"));
  assert.ok(!q("SELECT * FROM police_report WHERE date = 19120518").includes("Time Traveller"));
  const films = seenFilms("i see dead people. houston? there is no spoon", ["rosebud"]);
  assert.equal(films.length, 4);
  assert.deepEqual(seenFilms("houston", films), films, "a film counts once");
  const row = ["A man in a cape asked the doorman for Rosebud"];
  assert.match(eggText({ values: [row] }), /rosebud/);
  assert.equal(eggText({ values: Array(EGG_ROWS + 1).fill(row) }), "", "a SELECT * over the archive finds no egg");
  assert.equal(eggText(null), "");
  const s = freshState(); s.film = FILM_LINES.slice(0, 5);
  assert.ok(detectBadges({ ...base(), state: s }, []).map(b => b.name).includes("Film Buff"));
  const ev = (event, extra = {}) => detectBadges({ ...base(), event, ...extra }, []).map(b => b.name);
  assert.deepEqual(ev("suspects", { faces: 1 }), ["Paparazzo"]);
  assert.deepEqual(ev("suspects", { faces: 0 }), [], "an empty gallery earns nothing");
  const quick = { ...freshState(), queries: { 1: 2 } };
  assert.ok(ev("solve", { elapsed: 90000, state: quick }).includes("Speed Reader"));
  assert.ok(!ev("solve", { elapsed: 200000, state: quick }).includes("Speed Reader"));
  assert.ok(ev("answer", { norm: "4100", decoy: 4100 }).includes("Filed Under the 17th"));
  assert.ok(!ev("answer", { norm: "4100", decoy: undefined }).includes("Filed Under the 17th"));
  assert.ok(!ev("answer", { norm: "4100", decoy: 4100, chapter: 2 }).includes("Filed Under the 17th"));
  assert.ok(ev("answer", { norm: "17 may 1912", verdict: "eve" }).includes("Filed Under the 17th"), "the eve typed at step 1");
});

test("badges: each earns on its own event at its threshold, never one step short nor on another event", () => {
  const names = (extra) => detectBadges({ ...base(), rows: 3, ...extra }, []).map(b => b.name);
  const st = (queries, more = {}) => ({ ...freshState(), queries, ...more });
  const lines = (n) => Array(n).fill("x").join("\n");
  // [badges earned, context, a context one step short]
  const cases = [
    [["Tourist"], { sql: "SELECT\n  * FROM police_report", cols: 7 }],
    [["Needle"], { rows: 1 }],
    [["Haystack"], { rows: ROW_CAP + 1 }, { rows: ROW_CAP }],
    [["First JOIN", "Three's a Crowd"], { sql: "SELECT 1 FROM police_report JOIN police_report p ON 1 JOIN police_report q ON 1" }],
    [["Early HAVING"], { sql: "SELECT 1 FROM t HAVING 1", chapter: 3 }, { sql: "SELECT 1 FROM t HAVING 1", chapter: 4 }],
    [["Aliased"], { sql: "SELECT 1 AS x" }],
    [["Novelist"], { sql: lines(16) }, { sql: lines(15) }],
    [["Haiku"], { event: "solve", lines: 3, state: st({ 1: 2 }) }, { event: "solve", lines: 4, state: st({ 1: 2 }) }],
    [["Typo"], { error: true, state: st({}, { errorStreak: 5 }) }, { error: true, state: st({}, { errorStreak: 4 }) }],
    [["Persistent"], { state: st({ 1: 20 }) }, { state: st({ 1: 19 }) }],
    [["Sniper"], { event: "solve", lines: 5, state: st({ 1: 1 }) }, { event: "solve", lines: 5, state: st({ 1: 2 }) }],
    [["Insomniac"], { hour: 4 }, { hour: 5 }],
    [["First JOIN", "Trespasser"], { sql: "SELECT 1 FROM police_report JOIN lift_log ON 1" }],
    [["Archivist"], { sql: "SELECT name FROM sqlite_master" }],
    [["Anagram"], { event: "answer", norm: "paul sernine" }, { event: "answer", norm: "paul" }],
    [["Wrong Frenchman"], { event: "answer", norm: "horace velmont" }, { event: "answer", norm: "horace" }],
    [["Gentleman"], { event: "answer", norm: "arsene lupin" }, { event: "answer", norm: "lupin" }],
    [["Window Shopper"], { sql: "SELECT RANK() OVER(ORDER BY id) FROM t", chapter: 7 }, { sql: "SELECT RANK() OVER(ORDER BY id) FROM t", chapter: 8 }],
    [["Aliased", "Recursive"], { sql: "WITH  RECURSIVE r(x) AS (VALUES (1)) SELECT x FROM r" }],
    [["Egg Hunter"], { event: "code" }],
    [["Bouncer"], { sql: "SELECT DISTINCT place FROM t" }],
    [["Subpoena"], { sql: "SELECT 1 FROM t WHERE id IN ( SELECT id FROM u)" }],
    [["Null and Void"], { sql: "SELECT 1 FROM t WHERE x IS  NULL" }],
    [["Wildcard"], { sql: "SELECT 1 FROM t WHERE x LIKE  'D%'" }],
    [["Commentator"], { sql: "SELECT 1 /* x */" }],
    [["Top of the Class"], { sql: "SELECT id FROM t ORDER  BY id DESC, place  LIMIT  1" }, { sql: "SELECT id FROM t ORDER BY id DESC LIMIT 10" }],
    [["Madeleine"], { text: "a madeleine missing" }],
    [["Film Buff"], { state: st({}, { film: FILM_LINES.slice(0, 5) }) }, { state: st({}, { film: FILM_LINES.slice(0, 4) }) }],
    [["Time Traveller"], { sql: "SELECT 1 FROM t WHERE date = 19500101" }],
    [["Paparazzo"], { event: "suspects", faces: 1 }],
    [["Speed Reader"], { event: "solve", lines: 5, elapsed: 119999, state: st({ 1: 2 }) }, { event: "solve", lines: 5, elapsed: 120000, state: st({ 1: 2 }) }],
    [["Filed Under the 17th"], { event: "answer", norm: "4100", decoy: 4100 }, { event: "answer", norm: "4101", decoy: 4100 }],
    [["Lamplighter"], { event: "theme" }],
    [["Gare du Nord"], { event: "part1" }],
    [["Ganimard"], { event: "part2" }],
  ];
  for (const [want, ctx, short] of cases) {
    assert.deepEqual(names(ctx), want, JSON.stringify(ctx));
    if (short) assert.deepEqual(names(short), [], "one step short: " + JSON.stringify(short));
    if (!["theme", "part1"].includes(ctx.event))
      assert.deepEqual(names({ ...ctx, event: ctx.event === "theme" ? "part1" : "theme", faces: 1, decoy: 4100, norm: "4100" }).filter(n => n !== "Lamplighter"), [], "another event: " + want);
  }
  assert.ok(eggText({ values: Array(EGG_ROWS).fill(["rosebud"]) }).includes("rosebud"), "ten rows still count");
  for (const norm of ["paul sernine", "horace velmont", "arsene lupin"]) assert.deepEqual(names({ norm }), [], "a name typed in a query is no accusation");
});

test("story markup: bold and italic only, everything else escaped", () => {
  assert.equal(richText("**Ganimard** has *a cat*."), "<b>Ganimard</b> has <i>a cat</i>.");
  assert.equal(richText("*'sends regards'*"), "<i>'sends regards'</i>");
  assert.equal(richText("<script>x</script> **<b>**"), "&lt;script&gt;x&lt;/script&gt; <b>&lt;b&gt;</b>");
  assert.equal(richText("One.\n\nTwo *b*."), "<p>One.</p><p>Two <i>b</i>.</p>", "a blank line starts a paragraph");
  assert.equal(richText("Boxes:\n\n| Box | From |\n| Night | 00:00 |"),
    "<p>Boxes:</p><table><thead><tr><th>Box</th><th>From</th></tr></thead><tbody><tr><td>Night</td><td>00:00</td></tr></tbody></table>");
  assert.ok(!richText("| <i> | x |").includes("<i>"), "table cells are escaped too");
  for (const l of ["", "fr/", "es/"].filter((l) => fs.existsSync("site/" + l + "chapters.json"))) {   // each language's story too
    const d = JSON.parse(fs.readFileSync("site/" + l + "chapters.json", "utf8"));
    for (const c of d.chapters) assert.ok(!/\*/.test(richText(c.story).replace(/<\/?[bi]>/g, "")), "unbalanced markup in " + l + "chapter " + c.n);
    for (const e of Object.values(d.endings)) assert.ok(!/\*/.test(richText(e)), "unbalanced markup in an ending " + l);
  }
  if (fs.existsSync("site/season-1.json"))   // compete has its own Part I stories (story_compete), same markup rules
    for (const c of JSON.parse(fs.readFileSync("site/season-1.json", "utf8")).chapters)
      assert.ok(!/\*/.test(richText(c.story).replace(/<\/?[bi]>/g, "")), "unbalanced markup in compete chapter " + c.n);
});

test("suggestSql: contexts, the player's case, no values", () => {
  const T = { police_report: ["id", "date", "type"], hotel_register: ["guest", "suite"] };
  const at = (q, t = T) => { const r = suggestSql(q, q.length, t); return r ? r.items.map(i => i.text) : []; };
  assert.deepEqual(at("SELECT * FROM po"), ["police_report"]);
  assert.deepEqual(at("select * from police_report JOIN h"), ["hotel_register"]);
  assert.deepEqual(at("SELECT pr. FROM police_report pr"), []);   // caret at the end, not after pr.
  const q = "SELECT pr. FROM police_report AS pr", r = suggestSql(q, 10, T);
  assert.deepEqual(r.items.map(i => i.text), ["id", "date", "type"]);
  assert.equal(r.start, 10);
  assert.deepEqual(at("SELECT hotel_register.s"), ["suite"]);
  assert.equal(at("SELECT * FROM police_report WHERE d")[0], "date");   // columns of the query's tables first
  assert.deepEqual(at("sel"), ["select"]);
  assert.deepEqual(at("SEL"), ["SELECT"]);
  assert.ok(at("SELECT co").includes("count()"));
  assert.ok(at("SELECT CO").includes("COUNT()"));
  assert.equal(suggestSql("SELECT co", 9, T).items.find(i => i.kind === "function").insert, "count(");
  assert.deepEqual(at("SELECT * FROM police_report WHERE type = 'bu"), []);   // never inside a string
  assert.deepEqual(at("-- se"), []);
  assert.deepEqual(at("SELECT 12"), []);
  assert.equal(suggestSql("SELECT dat", 9, T), null);   // mid-word
  assert.deepEqual(at("SELECT select"), []);           // a complete word is not offered again
  assert.ok(at("SELECT * FROM police_report WHERE ").length === 0);
  for (const p of ["a", "s", "c", "d", "l", "o", "r", "t", "u"]) assert.ok(at("SELECT " + p).length <= SUGGEST_MAX);
});

test("suggestSql offers only the revealed tables, and only functions the strict terminal runs", () => {
  const sch = {};
  for (const t of Object.keys(data.chapters.flatMap(c => c.tables).reduce((o, t) => (o[t] = 1, o), {}))) sch[t] = ["x"];
  for (const ch of data.chapters) {
    const vis = visibleTables(data.chapters, { solved: data.chapters.filter(c => c.n < ch.n).map(c => c.n), part2: ch.n > 8 });
    const T = Object.fromEntries([...vis].map(t => [t, ["x"]]));
    for (const c of "abcdefghijklmnopqrstuvwxyz_") {
      for (const it of (suggestSql("SELECT * FROM " + c, 15, T) || { items: [] }).items) assert.ok(vis.has(it.text), it.text + " in chapter " + ch.n);
      for (const it of (suggestSql("SELECT " + c, 8, T) || { items: [] }).items) if (it.kind === "table") assert.ok(vis.has(it.text));
    }
  }
  const s = { t: [["a", "TEXT", 0], ["n", "INTEGER", 0]] };
  for (const f of SUGGEST_FUNCS) {
    assert.ok(!Object.hasOwn(SQLITE_FUNCS, f), f);
    const ok = arg => { const r = strictCheck("SELECT " + f + "(" + arg + ") FROM t", s); return !r || !/does not exist/.test(r.error); };
    assert.ok(ok("a") || ok("n"), f);
  }
  for (const f of ["ifnull", "iif", "strftime", "group_concat", "instr", "printf"]) assert.ok(!SUGGEST_FUNCS.includes(f) && !SUGGEST_KEYWORDS.includes(f.toUpperCase()));
});

test("formatSql changes only whitespace and keyword case, and is stable", () => {
  const squash = q => q.replace(/\s+/g, "").toLowerCase();
  // solution.sql is formatted by generate_db.format_sql, the Python port: the JS formatter must leave it as it is.
  const queries = fs.readFileSync(new URL("./solution.sql", import.meta.url), "utf8").split(/;\n/)
    .map(q => q.split("\n").filter(l => !l.startsWith("--")).join("\n").trim()).filter(Boolean).map(q => q + ";");
  assert.ok(queries.length > 20);
  for (const q of queries) {
    const one = q.replace(/\s+/g, " ");
    assert.equal(squash(formatSql(one)), squash(one), q);
    assert.equal(formatSql(one), q, "the Python and JS formatters agree: " + q);
    assert.equal(formatSql(q), q, "formatting twice changes nothing: " + q);
  }
  const f = formatSql("select name from person where name = 'Paul from Where' and born between 1850 and 1890 -- and so on\n or id = 1");
  assert.match(f, /'Paul from Where'/, "strings keep their case and words");
  assert.match(f, /BETWEEN 1850 AND 1890/, "BETWEEN's AND stays on its line");
  assert.match(f, /-- and so on\n  OR id = 1$/, "a line comment still ends its line");
  assert.equal(formatSql("select rank() over (partition by suite order by time) from t"),
    "SELECT RANK() OVER (PARTITION BY suite ORDER BY time)\nFROM t", "OVER (...) stays on one line");
});

test("suspects appear when met, and their notes when their chapter is reached", () => {
  const cast = data.cast, st = freshState();
  assert.deepEqual(metSuspects(cast, st, data.chapters), [], "chapter 1: nobody yet");
  st.solved = [1, 2]; st.suspects = [];
  assert.deepEqual(metSuspects(cast, st, data.chapters).map(s => s.name), ["Lord Ashcombe"], "chapter 3 names His Lordship");
  const ash = metSuspects(cast, st, data.chapters)[0];
  assert.equal(ash.notes.length, 1, "only the notes of chapters reached");
  const res = { values: [["Raul Ortega", 218], ["Paul Sernine", 202]] };
  assert.deepEqual(foundSuspects(cast, res, []), ["Paul Sernine", "Raul Ortega"], "a result shows them: met");
  assert.deepEqual(foundSuspects(cast, res, ["Raul Ortega"]), ["Paul Sernine"]);
  assert.deepEqual(foundSuspects(cast, { values: [["Ra\u00fal Ortega"]] }, []), ["Raul Ortega"], "FR/ES data's accents fold");
  const far = { values: Array(ROW_CAP).fill(["nobody"]).concat([["Horace Velmont"]]) };
  assert.deepEqual(foundSuspects(cast, far, []), [], "a row past the screen is not seen");
  st.suspects = ["Paul Sernine"];
  assert.ok(metSuspects(cast, st, data.chapters).some(s => s.name === "Paul Sernine" && s.notes.length === 0));
  st.solved = [1, 2, 3, 4, 5, 6, 7, 8]; st.part2 = true; st.solved.push(9, 10, 11);
  assert.equal(metSuspects(cast, st, data.chapters).length, 6, "chapter 12: all six met");
});

// The board's suspects strip crosses a suspect out once plot.CAST `cleared` is solved. Shortcut check: walking
// I-XII, a crossing never names an upcoming answer (a cast person) by elimination, and before VIII (the culprit)
// is solved no crossing ever leaves a single face standing, even with every suspect met early through a result.
test("the suspects strip never narrows the field to an upcoming answer", async () => {
  const cast = data.cast, names = cast.map(s => s.name);
  const answerOf = {};
  for (const ch of data.chapters) for (const nm of names) {
    const n = normalise(nm);
    if (ch.answer_sha256.includes(await sha256(n)) || ch.answer_sha256.includes(await sha256(n.split(" ").pop()))) answerOf[ch.n] = nm;
  }
  assert.deepEqual(answerOf, { 2: "Lord Ashcombe", 8: "Rupert Blakeney" });
  assert.ok(!cast.find(s => s.name === "Rupert Blakeney").cleared, "the culprit is never cleared");
  for (const s of cast) if (s.cleared) assert.ok(s.cleared >= s.meet && s.cleared <= 12, s.name);
  for (let k = 0; k <= 11; k++) for (const found of [[], names]) {
    const st = { ...freshState(), solved: [...Array(k).keys()].map(i => i + 1), part2: k >= 8, suspects: found, introduced: names };
    const strip = boardSuspects(cast, st, data.chapters), up = strip.filter(s => !s.cleared).map(s => s.name);
    const crossed = strip.length > up.length;
    if (k < 8 && crossed) assert.ok(up.length >= 2, "solved " + k + ": one face left standing");
    for (const [u, p] of Object.entries(answerOf)) if (Number(u) > k) {
      assert.ok(!strip.some(s => s.name === p && s.cleared), "solved " + k + ": " + p + " crossed out before chapter " + u);
      assert.ok(!(crossed && up.length === 1 && up[0] === p), "solved " + k + ": the strip names chapter " + u + "'s answer");
    }
  }
  const st = { ...freshState(), solved: [1, 2, 3, 4, 5, 6, 7, 8], part2: true, introduced: names };
  assert.deepEqual(boardSuspects(cast, st, data.chapters).filter(s => s.cleared).map(s => s.name), ["Lord Ashcombe", "Raul Ortega"]);
  assert.deepEqual(boardSuspects(cast, { ...st, introduced: [] }, data.chapters), [], "a face the pop-up has not shown stays off the strip");
});

test("route and winning query: what the clerk's own runs showed", async () => {
  const hashes = [await sha256("ashcombe")];
  let run = await scanRun(undefined, "SELECT 1", { values: [["nobody"]] }, hashes);
  assert.deepEqual(run, { last: "SELECT 1" });
  assert.equal(solveRoute(run), "unseen"); assert.equal(solveRoute(undefined), "unseen");
  assert.equal(winningQuery(run), "SELECT 1", "no result showed it: the last run before the answer");
  run = await scanRun(run, "FROM q2", { values: [["Lord Ashcombe", 212], ["Ortega", 218]] }, hashes);
  assert.equal(solveRoute(run), "found"); assert.equal(run.hit, "FROM q2");
  run = await scanRun(run, "FROM q3", null, hashes);
  assert.equal(winningQuery(run), "FROM q2", "the last query that showed the answer");
  run = await scanRun(run, "FROM q4", { values: [[212, "Lord", "Ashcombe"]] }, hashes);
  assert.equal(solveRoute(run), "same_result", "one row holding the answer: the solution's result, extra columns allowed");
  run = await scanRun(run, "FROM q5", { values: [["Ashcombe"], ["x"]] }, hashes);
  assert.equal(solveRoute(run), "same_result", "once seen, kept");
  const far = { values: Array(ROW_CAP).fill(["x"]).concat([["Ashcombe"]]) };
  assert.equal(solveRoute(await scanRun(undefined, "FROM q", far, hashes)), "unseen", "a row past the screen is not seen");
  assert.equal(solveRoute(await scanRun(undefined, "SELECT 'Ashcombe'", { values: [["Ashcombe"]] }, hashes)), "unseen", "a typed constant is no find");
  assert.equal(crackedHtml(""), "");
  assert.match(crackedHtml("SELECT '<b>'"), /&lt;b&gt;/);
});

test("How it's done: each chapter's box opens with every accepted answer, as submitAnswer types it, and not otherwise", async () => {
  const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8"));
  const key = fs.readFileSync("solution.sql", "utf8").split("\n").filter(l => /^-- {3,}\d+\. /.test(l)).map(l => l.slice(40).trim());
  const want = JSON.parse(execFileSync("python3", ["-c", "import json, generate_db as g, plot; V = g.plant_values(1912); " +
    "print(json.dumps([g.howto_payload(V, c) for c in plot.CHAPTERS]))"], { encoding: "utf8" }));
  assert.equal(key.length, 12);
  for (const ch of data.chapters) {
    const full = normalise(key[ch.n - 1]), typed = [key[ch.n - 1], ...(ch.answer_sha256.length > 1 ? [full.split(" ").pop()] : [])];
    for (const t of typed) {
      const norm = normalise(t), i = ch.answer_sha256.indexOf(await sha256(norm));
      assert.ok(i >= 0, "chapter " + ch.n + " accepts " + t);
      assert.deepEqual(await openHowto(ch.howto, norm, i), want[ch.n - 1], "chapter " + ch.n + " opens with " + t);
    }
    assert.equal(await openHowto(ch.howto, "not the answer", 0), null);
    assert.equal(await openHowto(ch.howto, full, 5), null, "no such form");
  }
  const html = howtoHtml(want[6]);
  assert.match(html, /^<div class="howto-done"><div class="label">HOW IT'S DONE<\/div><ol><li>/);
  assert.equal((html.match(/<pre class="sql-view">/g) || []).length, want[6].sql.length);
  assert.match(html, /The answer:/);
  assert.equal(howtoHtml(null), "", "an older save shows nothing extra");
  assert.equal(howtoHtml({ steps: ["<b>`x`</b>"], sql: [["", "SELECT 1"]] }).includes("&lt;b&gt;<code>x</code>"), true);
  assert.deepEqual(freshState().howto, {});
});

test("case-board cards: a portrait for a cast person, the chapter's icon otherwise", () => {
  assert.deepEqual(cardPicture(2, "Lord Ashcombe"), { src: "portraits/ashcombe.jpg", face: true });
  assert.deepEqual(cardPicture(8, "blakeney"), { src: "portraits/blakeney.jpg", face: true });
  assert.deepEqual(cardPicture(12, "Cagliostro"), { src: "portraits/comtesse.jpg", face: true });
  assert.deepEqual(cardPicture(3, "75-2041"), { src: "icons/ch03.png", face: false });
  assert.deepEqual(cardPicture(5, undefined), { src: "icons/ch05.png", face: false }, "an old save without the answer");
  for (let n = 1; n <= 12; n++) assert.ok(fs.existsSync("site/" + cardPicture(n, "").src));
});


test("consent defaults: Europe denied; elsewhere analytics, and ads once they run", () => {
  assert.equal(CONSENT_REGIONS.length, 32);   // 27 EU + IS, LI, NO + GB, CH
  const ads = ["ad_storage", "ad_user_data", "ad_personalization"];
  for (const on of [false, true]) {
    const [eu, rest] = consentDefaults(on);
    assert.ok(["FR", "DE", "IE", "NO", "IS", "LI", "GB", "CH"].every(r => eu.region.includes(r)));
    assert.ok(!eu.region.includes("US") && !("region" in rest));
    for (const k of [...ads, "analytics_storage"]) assert.equal(eu[k], "denied");
    assert.equal(rest.analytics_storage, "granted");
    for (const k of ads) assert.equal(rest[k], on ? "granted" : "denied");
    assert.equal(eu.wait_for_update, on ? 500 : undefined);   // Google's message is async; the banner's Yes is not awaited
  }
});

test("track sends nothing after a No or without gtag", () => {
  assert.equal(track("chapter_open", { chapter: 1, mode: "learn" }), false);   // node: no window
  const calls = [], store = {};
  globalThis.window = { gtag: (...a) => calls.push(a) };
  const ls = Object.getOwnPropertyDescriptor(globalThis, "localStorage");
  Object.defineProperty(globalThis, "localStorage", { configurable: true, value: { getItem: k => store[k] ?? null } });
  try {
    assert.equal(track("badge", { name: "x" }), true);   // not answered: Consent Mode's defaults decide
    store["ritz.consent"] = "no";
    assert.equal(track("badge", { name: "x" }), false);   // the banner governs until Google's message is live
    store["ritz.consent"] = "yes";
    assert.equal(track("badge", { name: "x" }), true);
    assert.equal(calls.length, 2);
    assert.deepEqual(calls[0], ["event", "badge", { name: "x" }]);
    delete window.gtag;
    assert.equal(track("badge", { name: "x" }), false);   // consent but gtag.js never set up
    delete store["ritz.consent"];
    assert.equal(track("chapter_open", { chapter: 1 }), true);   // not answered, GA not loaded: kept for a Yes (R1-16)
    assert.equal(calls.length, 2, "nothing sent before the Yes");
  } finally {
    delete globalThis.window;
    if (ls) Object.defineProperty(globalThis, "localStorage", ls); else delete globalThis.localStorage;
  }
});

test("ads on: Google's message governs only once its CMP is live, else the banner asks", () => {
  // The 2026-10-19 state before AdSense approval: __tcfapi answers, but nothing is loaded.
  assert.equal(cmpLive(null), false);
  assert.equal(cmpLive({ cmpStatus: null, gdprApplies: null }), false);
  assert.equal(cmpLive({ cmpStatus: "stub", gdprApplies: undefined }), false);
  assert.equal(cmpLive({ cmpStatus: "loaded", gdprApplies: true }), false);   // loaded but silent: the live site before approval
  assert.equal(cmpLive({ cmpStatus: "loaded", gdprApplies: false }), true);   // outside the GDPR: Google decides not to ask
  for (const e of ["cmpuishown", "tcloaded", "useractioncomplete"]) assert.equal(cmpLive({ eventStatus: e }), true, e);
  assert.equal(consentPath({}), "wait");
  assert.equal(consentPath({ waited: true }), "own");     // CMP_WAIT_MS passed after the ads script loaded
  assert.equal(consentPath({ failed: true }), "own");     // ads script blocked: no wait
  assert.equal(consentPath({ live: true, waited: true }), "google");
  assert.equal(CMP_WAIT_MS, 3000);
  assert.equal(googleStats({ modeStatus: 1 }), "granted");
  assert.equal(googleStats({ modeStatus: 2 }), "denied");
  assert.equal(googleStats({ modeStatus: 0 }), "unknown");
  assert.equal(googleStats({ tc: { gdprApplies: true, eventStatus: "cmpuishown" } }), "unknown");   // not answered yet
  assert.equal(googleStats({ tc: { gdprApplies: true, eventStatus: "useractioncomplete", purpose: { consents: { 1: true } } } }), "granted");
  assert.equal(googleStats({ tc: { gdprApplies: true, eventStatus: "tcloaded", purpose: { consents: {} } } }), "denied");
  assert.equal(googleStats({ tc: { gdprApplies: false, eventStatus: "tcloaded" } }), "unknown");
});

test("GA_ID is empty or a GA4 measurement ID", () => {
  assert.match(GA_ID, /^(G-[A-Z0-9]+)?$/);
});

test("ad slot: one responsive AdSense unit once AD_SLOT is filled", () => {
  assert.match(ADS_CLIENT, /^ca-pub-\d{16}$/);
  assert.match(AD_SLOT, /^(\d+)?$/);
  assert.equal(ADS_ON, AD_SLOT !== "");   // pasting the slot id is the whole switch-on
  const html = adSlotHtml("ca-pub-9765732642926043", "1234567890");
  assert.match(html, /^<ins class="adsbygoogle" style="display:block" /);
  assert.match(html, /data-ad-client="ca-pub-9765732642926043"/);
  assert.match(html, /data-ad-slot="1234567890"/);
  assert.match(html, /data-ad-format="auto" data-full-width-responsive="true"><\/ins>$/);
});

test("ad box: Google's ad only once filled, else the house ad comes back", () => {
  const at = (o) => adOutcome({ status: undefined, height: 0, elapsed: 0, failed: false, ...o });
  assert.equal(at({}), "wait");
  assert.equal(at({ status: "filled", height: 250 }), "ad");
  assert.equal(at({ status: "filled", height: 0 }), "wait");                     // filled but not laid out yet
  assert.equal(at({ status: "filled", height: 0, elapsed: AD_WAIT_MS }), "house");
  assert.equal(at({ status: "unfilled" }), "house");                             // Google had no ad (or no approval)
  assert.equal(at({ failed: true }), "house");                                   // script blocked or offline
  assert.equal(at({ failed: true, status: "filled", height: 250 }), "house");
  assert.equal(at({ elapsed: AD_WAIT_MS - 1 }), "wait");
  assert.equal(at({ elapsed: AD_WAIT_MS }), "house");                            // nothing came back in time
  assert.ok(AD_WAIT_MS >= 3000 && AD_WAIT_MS <= 6000);
});

test("game: Google's ad is requested only once the landing card is hidden, consent still starts at boot", () => {
  const app = fs.readFileSync("site/app.js", "utf8");
  const boot = app.slice(app.indexOf("async function boot()"), app.indexOf("$(\"btn-investigate\").disabled"));
  assert.match(boot, /initConsent\(\);\n\s+initAds\(\{ slot: false \}\);/);   // the script (and Google's message) at boot
  assert.doesNotMatch(boot, /showAd\(/);
  assert.match(app, /\$\("landing"\)\.hidden = true; showAd\(\);/);            // the one place the landing card hides
  assert.equal(app.match(/\$\("landing"\)\.hidden = true/g).length, 1);
  const stats = fs.readFileSync("site/stats.js", "utf8");
  assert.match(stats, /if \(!adsOn\(\) \|\| !AD_SLOT \|\| adStarted\) return;\n\s+adStarted = true;/);   // once only
});

test("a comma join with nothing to match is refused before it can hang the page", () => {
  assert.ok(cartesian("SELECT count(*) FROM bank_transaction, cab_ride"));
  assert.ok(cartesian("select * from a as x, b"));
  assert.ok(!cartesian("SELECT * FROM a, b WHERE a.id = b.a_id"));
  assert.ok(!cartesian("SELECT * FROM a JOIN b ON a.id = b.a_id"));
  assert.ok(!cartesian("SELECT * FROM a -- , b\nWHERE 1"), "a comment is not a join");
  assert.ok(!cartesian("SELECT 'a, b' FROM t"), "a string is not a join");
});

test("themeButtonHtml: a sun offers the day edition, a moon the night edition, pure ASCII", () => {
  const night = themeButtonHtml("night"), day = themeButtonHtml("day");
  assert.match(night, /class="icon sun"/); assert.match(night, />Day edition</); assert.doesNotMatch(night, /moon/);
  assert.match(day, /class="icon moon"/); assert.match(day, />Night edition</); assert.doesNotMatch(day, /sun/);
  for (const s of [night, day]) assert.match(s, /^[ -~]*$/);
});

test("erdButtonHtml: an enlarge icon, an X once the schema is large, named either way, pure ASCII", () => {
  const big = erdButtonHtml(true), small = erdButtonHtml(false);
  assert.equal(big.label, "Close the schema"); assert.match(big.html, /class="icon close"/); assert.doesNotMatch(big.html, /enlarge/);
  assert.equal(small.label, "Enlarge the schema"); assert.match(small.html, /class="icon enlarge"/); assert.doesNotMatch(small.html, /close/);
  for (const b of [big, small]) { assert.match(b.html + b.label, /^[ -~]*$/); assert.doesNotMatch(b.html, /btn-text/, "icon only"); }
});

test("mastheadChapterHtml: only the current chapter's numeral is bold", () => {
  assert.equal(mastheadChapterHtml(1, 8, false), "Chapter <b>I</b> of VIII");
  assert.equal(mastheadChapterHtml(3, 8, true), "Reviewing chapter <b>III</b> of VIII");
  assert.equal(mastheadChapterHtml(12, 12, false), "Chapter <b>XII</b> of XII");
  for (const h of [mastheadChapterHtml(9, 12, true), mastheadChapterHtml(8, 8, false)]) assert.equal(h.match(/<b>/g).length, 1);
});

test("resultsLink: the season's public board, board URL and season id encoded", () => {
  const board = "https://x.invalid/exec?a=1&b=2";
  const u = new URL(resultsLink(board, "s1 &x"), "https://mystery.example/");
  assert.equal(u.pathname, "/leaderboard.html");
  assert.equal(u.searchParams.get("data"), board);
  assert.equal(u.searchParams.get("season"), "s1 &x");
  assert.equal(freshState().closedSeen, false, "the close pop-up shows once per close");
});

test("compete has no Suspects gallery: learn's cards would point at learn's traps", () => {
  assert.equal(suspectsOn(freshState()), true);
  assert.equal(suspectsOn({ ...freshState(), mode: "compete" }), false);
});

// --- The strict terminal (PostgreSQL's rules, site/strict.js strictCheck) --------------------------------------
// The plot's queries and the game schema come from generate_db.py --queries (plant_values and site/mystery.sqlite's schema, no build: fast).
const plotDump = JSON.parse(execFileSync("python3", ["generate_db.py", "--queries"], { encoding: "utf8" }));
const GAME = plotDump.schema;

test("strict terminal: every plot query (learn and seasons 1-5, LIKE traps also as ILIKE) and solution.sql passes", () => {
  assert.ok(plotDump.queries.length > 1000, "the dump lists the plot's queries");
  for (const [label, q] of plotDump.queries) assert.equal(strictCheck(q, GAME, true), null, label + ": " + q);
  const sol = fs.readFileSync("solution.sql", "utf8").split(/;\n/).map(q => q.split("\n").filter(l => !l.startsWith("--")).join("\n").trim()).filter(Boolean);
  assert.ok(sol.length > 20);
  for (const q of sol) assert.equal(strictCheck(q + ";", GAME, true), null, q);
});

test("strict terminal: each rule refuses its example, with PostgreSQL's error line and a handbook anchor", () => {
  const cases = [
    ["group-by", "SELECT dropoff, date FROM cab_ride GROUP BY dropoff", /column "cab_ride.date" must appear in the GROUP BY clause/],
    ["group-by", "SELECT * FROM cab_ride GROUP BY dropoff", /must appear in the GROUP BY/],
    ["group-by", "SELECT plate, COUNT(*) FROM cab_ride", /column "cab_ride.plate" must appear/],
    ["group-by", "SELECT p.name, COUNT(*) FROM person AS p JOIN address AS a ON a.id = p.address_id GROUP BY a.street", /"p.name"/],
    ["having", "SELECT plate FROM cab_ride HAVING COUNT(*) > 1", /must appear in the GROUP BY/],
    ["order-by-grouped", "SELECT dropoff FROM cab_ride GROUP BY dropoff ORDER BY date", /"cab_ride.date" must appear/],
    ["distinct-order", "SELECT DISTINCT dropoff FROM cab_ride ORDER BY date", /^for SELECT DISTINCT, ORDER BY expressions must appear in select list$/],
    ["double-quotes", "SELECT id FROM police_report WHERE place = \"Hotel Ritz\"", /^column "Hotel Ritz" does not exist$/],
    ["double-quotes", "SELECT \"Plate\" FROM cab_ride", /column "Plate" does not exist/],
    ["double-quotes", "SELECT id FROM \"Cab_Ride\"", /relation "Cab_Ride" does not exist/],
    ["double-quotes", "SELECT COUNT(*) AS 'total' FROM person", /syntax error at or near "'total'"/],
    ["double-quotes", "SELECT `plate` FROM cab_ride", /syntax error/],
    ["double-equals", "SELECT id FROM police_report WHERE date == 19120518", /^operator does not exist: integer == integer$/],
    ["types", "SELECT id FROM cab_ride WHERE time < 600", /^operator does not exist: text < integer$/],
    ["types", "SELECT id FROM police_report WHERE date = '19120518'", /^operator does not exist: integer = text$/],
    ["types", "SELECT id FROM cab_ride WHERE plate = 752041", /text = integer/],
    ["types", "SELECT id FROM police_report WHERE date LIKE '191205%'", /integer ~~ unknown/],
    ["types", "SELECT id FROM police_report WHERE date ILIKE '191205%'", /integer ~~\* unknown/],
    ["types", "SELECT SUM(plate) FROM cab_ride", /function sum\(text\) does not exist/],
    ["types", "SELECT SUM(fare > 3) FROM cab_ride", /function sum\(boolean\) does not exist/],
    ["types", "SELECT time + 1 FROM cab_ride", /text \+ integer/],
    ["aliases", "SELECT fare * 2 AS f FROM cab_ride WHERE f > 10", /^column "f" does not exist$/],
    ["aliases", "SELECT dropoff, COUNT(*) AS n FROM cab_ride GROUP BY dropoff HAVING n >= 3", /column "n" does not exist/],
    ["aliases", "SELECT dropoff, COUNT(*) AS n FROM cab_ride GROUP BY dropoff ORDER BY n + 1", /column "n" does not exist/],
    ["boolean", "SELECT id FROM police_report WHERE 1", /^argument of WHERE must be type boolean, not type integer$/],
    ["boolean", "SELECT id FROM hotel_register WHERE price", /argument of WHERE/],
    ["boolean", "SELECT id FROM cab_ride WHERE fare > 1 AND 2", /argument of AND/],
    ["boolean", "SELECT id FROM cab_ride WHERE NOT plate", /argument of NOT must be type boolean, not type text/],
    ["boolean", "SELECT CASE WHEN fare THEN 1 END FROM cab_ride", /argument of CASE\/WHEN/],
    ["boolean", "SELECT c.id FROM cab_ride AS c JOIN address AS a ON 1", /argument of JOIN\/ON/],
    ["limit-offset", "SELECT id FROM cab_ride LIMIT 5, 10", /^LIMIT #,# syntax is not supported$/],
    ["coalesce", "SELECT IFNULL(occupation, 'none') FROM person", /function ifnull\(text, unknown\) does not exist/],
    ["like-ilike", "SELECT id FROM cab_ride WHERE plate GLOB '75*'", /syntax error at or near "GLOB"/],
    ["like-ilike", "SELECT id FROM cab_ride WHERE plate REGEXP '75'", /syntax error/],
    ["date-functions", "SELECT strftime('%Y', 'now') FROM police_report", /function strftime/],
    ["group-concat", "SELECT group_concat(plate) FROM cab_ride", /function group_concat/],
    ["types", "SELECT fare || date FROM cab_ride", /^operator does not exist: integer \|\| integer$/],
    ["like-ilike", "SELECT id FROM person WHERE name = 'x' COLLATE NOCASE", /collation "nocase"/],
    ["coalesce", "SELECT id FROM person WHERE occupation IS 'jeweller'", /syntax error/],
    ["iif", "SELECT MAX(fare, 3) FROM cab_ride", /function max\(integer, integer\)/],
    ["date-functions", "SELECT date(date, '+1 day') FROM police_report", /^function date\(integer, unknown\) does not exist$/],
    ["date-functions", "SELECT time(time, '+1 hour') FROM cab_ride", /function time\(text, unknown\)/],
    ["types", "SELECT plate FROM cab_ride UNION SELECT fare FROM cab_ride", /^UNION types text and integer cannot be matched$/],
    ["types", "SELECT id, plate FROM cab_ride INTERSECT SELECT id, date FROM police_report", /^INTERSECT types text and integer cannot be matched$/],
    ["types", "SELECT fare FROM cab_ride EXCEPT SELECT plate FROM cab_ride", /^EXCEPT types integer and text cannot be matched$/],
    ["double-equals", "SELECT id FROM cab_ride WHERE plate == '75' AND (", /==/],   // the parser gives up, the token scan still refuses
  ];
  for (const [anchor, q, re] of cases) {
    const r = strictCheck(q, GAME);
    assert.ok(r, "refused: " + q);
    assert.equal(r.anchor, anchor, q);
    assert.match(r.error, re, q);
    assert.ok(r.why.length > 30 && /^[ -~]+$/.test(r.why + r.error), "a plain ASCII sentence: " + q);
  }
  assert.match(strictCheck(cases[0][1], GAME).why, /add cab_ride.date to GROUP BY/, "the why names the column");
  const html = strictHtml(strictCheck(cases[0][1], GAME));
  assert.match(html, /^<div class="error strict"><div class="pg-error">ERROR: column "cab_ride.date" must appear/);
  assert.match(html, /href="https:\/\/alephb\.uk\/learn\/group-by-having\.html#group-by" target="_blank" rel="noopener">Grammar: GROUP BY<\/a>/, "the game links alephb.uk directly");
  assert.match(strictHtml(strictCheck(cases[0][1], GAME), ""), /href="group-by-having\.html#group-by"/, "the exercises page links it relative");
  assert.match(strictHtml({ error: "<b>", why: "<i>", anchor: "types" }), /&lt;b&gt;.*&lt;i&gt;/, "escaped");
});

test("strict terminal: every replacement a refusal or the grammar page suggests names only functions SQLite has", () => {
  const have = new Set(JSON.parse(execFileSync("python3", ["-c",
    "import sqlite3, json; print(json.dumps([r[0] for r in sqlite3.connect(':memory:').execute('SELECT DISTINCT name FROM pragma_function_list')]))"],
    { encoding: "utf8" })));
  const grammar = fs.readdirSync("site/learn").filter((f) => f.endsWith(".html")).sort().map((f) => fs.readFileSync("site/learn/" + f, "utf8")).join("\n");
  const writes = [...grammar.matchAll(/<tr><td>[^<]*<\/td><td>([^<]*)<\/td><\/tr>/g)].map(m => m[1]);
  assert.ok(writes.some(w => /CASE WHEN a &gt; b/.test(w)), "the Write column is read");
  const whys = Object.keys(SQLITE_FUNCS).map(f => strictCheck("SELECT " + f + "(fare, 3) FROM cab_ride", GAME).why);
  whys.push(strictCheck("SELECT MAX(fare, 3) FROM cab_ride", GAME).why, strictCheck("SELECT date(plate, '+1 day') FROM cab_ride", GAME).why);
  for (const s of [...writes, ...whys])
    for (const [, f] of s.replace(/^.*?: (write|use) /, "").matchAll(/\b([A-Za-z_]+)\(/g))
      assert.ok(SQL_KEYWORDS.has(f.toLowerCase()) || have.has(f.toLowerCase()), f + "() does not run in SQLite: " + s);
});

test("strict terminal: valid PostgreSQL is never refused", () => {
  const ok = [
    "SELECT COUNT(*) FROM cab_ride HAVING COUNT(*) > 1",
    "SELECT p.id, p.name, COUNT(*) FROM person AS p JOIN bank_account AS b ON b.person_id = p.id GROUP BY p.id",
    "SELECT * FROM person GROUP BY id",
    "SELECT dropoff, COUNT(*) AS n FROM cab_ride GROUP BY dropoff ORDER BY n DESC",
    "SELECT dropoff AS d, COUNT(*) FROM cab_ride GROUP BY d ORDER BY 2 DESC",
    "SELECT dropoff, COUNT(*) FROM cab_ride GROUP BY 1",
    "SELECT plate FROM cab_ride LIMIT 3",
    "SELECT plate FROM cab_ride WHERE plate ILIKE '75-%' AND pickup NOT ILIKE '%gare%'",
    "SELECT \"plate\" FROM \"cab_ride\"",
    "SELECT DISTINCT dropoff FROM cab_ride ORDER BY dropoff",
    "SELECT DISTINCT c.dropoff FROM cab_ride AS c ORDER BY dropoff",
    "SELECT DISTINCT * FROM suite ORDER BY floor",
    "SELECT suite, RANK() OVER (ORDER BY COUNT(*) DESC) FROM room_service GROUP BY suite",
    "SELECT id, SUM(amount) OVER (PARTITION BY account_id ORDER BY date) FROM bank_transaction",
    "SELECT COALESCE(occupation, 'none') FROM person",
    "SELECT id FROM cab_ride WHERE time < '06:00' AND (fare > 3 OR currency = 'pound')",
    "SELECT plate || ' ' || fare FROM cab_ride",
    "SELECT id FROM person WHERE occupation IS NOT NULL AND name IS DISTINCT FROM 'x'",
    "SELECT a.street, (SELECT COUNT(*) FROM person AS p WHERE p.address_id = a.id) AS n FROM address AS a ORDER BY n DESC",
    "SELECT name FROM person WHERE EXISTS (SELECT 1 FROM bank_account AS b WHERE b.person_id = person.id)",
    "SELECT CASE WHEN fare > 5 THEN 'dear' ELSE 'cheap' END AS kind, COUNT(*) FROM cab_ride GROUP BY kind",
    "SELECT CASE WHEN fare > 5 THEN 'dear' ELSE 'cheap' END, COUNT(*) FROM cab_ride GROUP BY CASE WHEN fare > 5 THEN 'dear' ELSE 'cheap' END",
    "SELECT id FROM cab_ride ORDER BY id LIMIT 5 OFFSET 10",
    "WITH x AS (SELECT dropoff, COUNT(*) AS n FROM cab_ride GROUP BY dropoff) SELECT dropoff FROM x WHERE n > 2",
    "SELECT COUNT(*) FILTER (WHERE fare > 3) FROM cab_ride",
    "SELECT LOWER(name) FROM person WHERE LOWER(name) LIKE '%grim%'",
    "SELECT id FROM cab_ride WHERE CAST(substr(time, 1, 2) AS INTEGER) < 6",
    "SELECT * FROM sqlite_master",
    "SELECT plate FROM cab_ride UNION SELECT guest_name FROM hotel_register ORDER BY 1",
    "SELECT name FROM person WHERE address_id IN (SELECT id FROM address WHERE number = 27)",
    "SELECT ROUND(AVG(fare), 1) AS avg_fare FROM cab_ride",
    "SELECT MAX(date) - MIN(date) FROM police_report",
    "SELECT name FROM person p WHERE p.born_year > 1870",
    "SELECT t.* FROM telegram AS t WHERE t.suite = 214",
    "SELECT id FROM person WHERE name = 'O''Brien'; SELECT 1;",
    "SELECT r.suite, COUNT(*) FROM room_service AS r JOIN suite AS s ON s.id = r.suite GROUP BY r.suite ORDER BY COUNT(*) DESC",
    "SELECT 'a' = 'a' AS same",
    "SELECT id FROM police_report WHERE TRUE",
    "SELECT x.n FROM (SELECT COUNT(*) AS n FROM cab_ride) AS x",
    "SELECT plate, fare FROM cab_ride UNION ALL SELECT guest_name, price FROM hotel_register",
    "SELECT plate FROM cab_ride UNION SELECT NULL",
    "SELECT fare FROM cab_ride UNION SELECT AVG(fare) FROM cab_ride",
    "SELECT fare FROM cab_ride UNION SELECT '3'",
    "WITH s AS (SELECT suite, time FROM lift_log UNION ALL SELECT suite, time FROM room_service) SELECT suite, COUNT(*) FROM s GROUP BY suite",
    "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 5) SELECT x FROM n",
    "SELECT LEFT(plate, 2), RIGHT(plate, 4) FROM cab_ride WHERE LEFT(plate, 3) = '75-'",
    "SELECT fare::text, plate::integer + 1, (fare * 2)::numeric(6, 2) AS f FROM cab_ride WHERE time::text < '06:00'",
    "SELECT date('1912-05-18'), id FROM police_report",
  ];
  for (const q of ok) assert.equal(strictCheck(q, GAME, true), null, q);
  for (const q of ["PRAGMA table_info(person)", "SELECT * FROM pragma_table_info('person')", "SELECT"])
    assert.equal(strictCheck(q, GAME), null, "syntax the parser does not know goes to SQLite: " + q);
});

test("strict terminal: ILIKE runs as REGEXP bound to a case-insensitive LIKE, strings untouched", () => {
  assert.equal(toSqlite("SELECT x FROM t WHERE a ILIKE '%b%' AND c NOT ilike 'ILIKE'"), "SELECT x FROM t WHERE a REGEXP '%b%' AND c NOT REGEXP 'ILIKE'");
  assert.equal(toSqlite("SELECT 1"), "SELECT 1");
  assert.equal(toSqlite("SELECT LEFT(name, 3), right(name, n + 1) FROM t LEFT JOIN u ON 1 = 1 -- left(x, 1) 'a::b'"),
    "SELECT substr(name, 1, 3), substr(name, -(n + 1), n + 1) FROM t LEFT JOIN u ON 1 = 1 -- left(x, 1) 'a::b'");
  assert.equal(toSqlite("SELECT '7'::int, (a + b)::text, p.price::numeric(5, 2), a::int::text, COUNT(*)::text, x::double precision, 'a::b'"),
    "SELECT CAST('7' AS INTEGER), CAST((a + b) AS TEXT), CAST(p.price AS NUMERIC), CAST(CAST(a AS INTEGER) AS TEXT), CAST(COUNT(*) AS TEXT), CAST(x AS REAL), 'a::b'");
  // the translation runs, gives PostgreSQL's answers, and generate_db.sqlite_sql writes the same SQLite
  const q = "SELECT LEFT('Croissant', 3), RIGHT('Croissant', 4), RIGHT('Croissant', 0), RIGHT('Bun', 9), '7'::int + 1, '2.5'::numeric * 2, 12::text || 'x', '2026-03-05'::date";
  const got = execFileSync("python3", ["-c", "import sqlite3, sys, json, generate_db as g; assert g.sqlite_sql(sys.argv[1]) == sys.argv[2]; " +
    "print(json.dumps(sqlite3.connect(':memory:').execute(sys.argv[2]).fetchall()))", q, toSqlite(q)], { encoding: "utf8" });
  assert.deepEqual(JSON.parse(got), [["Cro", "sant", "", "Bun", 8, 5.0, "12x", "2026-03-05"]]);
  assert.equal(strictCheck(q, GAME, true), null, "accepted");
  assert.equal(ilike("%ritz%", "Hotel RITZ"), 1);
  assert.equal(ilike("75-_04_", "75-2041"), 1);
  assert.equal(ilike("75-_04", "75-2041"), 0, "anchored at both ends");
  assert.equal(ilike("a.c", "abc"), 0, "regex characters are literal");
  assert.equal(ilike("10!%", "10%", "!"), 1);
  assert.equal(ilike("10!%", "100", "!"), 0);
  assert.equal(ilike(null, "x"), null);
  assert.equal(ilike("%", "line\nbreak"), 1);
});

test("an errored query counts as a query but is not kept in History", () => {
  const s = freshState();
  recordQuery(s, 1, "SELECT 1", null);
  recordQuery(s, 1, "SELECT bad", "ERROR: column \"bad\" does not exist");
  recordQuery(s, 1, "SELECT 2\nFROM t", "no such table: t");
  assert.equal(s.queries[1], 3);
  assert.equal(s.totalQueries, 3);
  assert.deepEqual(s.history, ["SELECT 1"]);
  assert.equal(s.errorStreak, 2, "errors still feed the Typo badge");
  assert.equal(s.lastQueryLines, 2);
  recordQuery(s, 1, "SELECT 3", null);
  assert.equal(s.errorStreak, 0);
  assert.deepEqual(s.history, ["SELECT 3", "SELECT 1"]);
  s.solved.push(1); recordQuery(s, 1, "SELECT 4", null);
  assert.equal(s.queries[1], 4, "a solved chapter's count (the rank) stays (R1-6)");
  assert.equal(s.totalQueries, 5);
  const c = { ...freshState(), mode: "compete" };
  recordQuery(c, 2, "SELECT x", "error");
  assert.equal(competeStats(c).queries, 1, "compete rows count it too");
  assert.deepEqual(c.history, []);
});

test("europeanZone: Europe's time zones wait for the banner's Yes, the rest are counted at once", () => {
  for (const tz of ["Europe/Paris", "Europe/London", "Atlantic/Reykjavik", "Atlantic/Canary", "Arctic/Longyearbyen", "", undefined])
    assert.equal(europeanZone(tz), true, tz);
  for (const tz of ["America/New_York", "Asia/Kolkata", "Africa/Casablanca", "Atlantic/Bermuda", "Australia/Sydney"])
    assert.equal(europeanZone(tz), false, tz);
});

test("chapter_queries milestones: 1, 5 and 20 queries, once each, catching up one per run", () => {
  assert.equal(queryMilestone(0, 0), 0);
  assert.equal(queryMilestone(1, 0), 1);
  assert.equal(queryMilestone(2, 1), 0, "already sent");
  assert.equal(queryMilestone(5, 1), 5);
  assert.equal(queryMilestone(19, 5), 0);
  assert.equal(queryMilestone(20, 5), 20);
  assert.equal(queryMilestone(40, 20), 0, "nothing past 20");
  assert.equal(queryMilestone(7, undefined), 1, "a chapter begun before the tracker sends the lowest missing one first");
  assert.deepEqual(freshState().milestones, {}, "kept in the saved state");
});

test("GA guards: once per key per page load, the first three failed runs, the leave payload", () => {
  const seen = new Set();
  assert.equal(firstTime(seen, "a"), true);
  assert.equal(firstTime(seen, "a"), false, "once");
  assert.equal(firstTime(seen, "b"), true);
  const calls = [];
  globalThis.window = { gtag: (...a) => calls.push(a) };
  const ls = Object.getOwnPropertyDescriptor(globalThis, "localStorage");
  Object.defineProperty(globalThis, "localStorage", { configurable: true, value: { getItem: () => null } });
  try {
    assert.equal(useFeature("schema_enlarge", { chapter: 2 }), true);
    assert.equal(useFeature("schema_enlarge", { chapter: 3 }), false, "once per feature per page load");
    assert.equal(useFeature("try_it", { exercise: "x" }, "try_it:x"), true);
    assert.equal(useFeature("try_it", { exercise: "y" }, "try_it:y"), true, "try_it: once per slug");
    assert.equal(useFeature("try_it", { exercise: "x" }, "try_it:x"), false);
    assert.equal(trackOnce("leave:4", "chapter_leave", { chapter: 4 }), true);
    assert.equal(trackOnce("leave:4", "chapter_leave", { chapter: 4 }), false);
    assert.deepEqual(calls.map((c) => c[2]), [{ feature: "schema_enlarge", chapter: 2 }, { feature: "try_it", exercise: "x" }, { feature: "try_it", exercise: "y" }, { chapter: 4 }]);
  } finally {
    delete globalThis.window;
    if (ls) Object.defineProperty(globalThis, "localStorage", ls); else delete globalThis.localStorage;
  }
  const fails = {};
  const err = t => ({ kind: "error", rule: "", type: t }), refused = rule => ({ kind: "refused", rule, type: "refused" });
  assert.equal(queryFail(fails, 1, { kind: "ok" }), null, "a run that worked is no failure");
  assert.deepEqual(queryFail(fails, 1, err("no_table")), err("no_table"));
  assert.deepEqual(queryFail(fails, 1, refused("group-by")), refused("group-by"));
  assert.deepEqual(queryFail(fails, 1, refused("cartesian")), refused("cartesian"));
  assert.equal(queryFail(fails, 1, err("other")), null, "only the first " + QUERY_FAILS);
  assert.deepEqual(queryFail(fails, 2, err("other")), err("other"), "counted per chapter");
  assert.deepEqual(freshState().fails, {}, "kept in the saved state");
  assert.deepEqual(freshState().hints, [], "hint_open once per chapter, kept in the saved state");
  const chapters = [1, 2, 3, 4, 5, 6, 7, 8].map((n) => ({ n }));
  const s = { ...freshState(), solved: [1, 2], opened: { 3: 1000 }, queries: { 3: 7 } };
  assert.deepEqual(chapterLeave(s, chapters, 61000), { chapter: 3, mode: "learn", seconds: 60, queries: 7 });
  assert.equal(chapterLeave({ ...s, opened: {} }, chapters, 61000), null, "a chapter never opened");
  assert.equal(chapterLeave({ ...s, solved: [1, 2, 3, 4, 5, 6, 7, 8], opened: { 8: 1 } }, chapters), null, "Part I done, the code not given: nothing open");
  assert.equal(levelId("Warm-up"), "warm-up");
});

test("New investigation asks in the #reset dialog: Cancel first and focused, erasing only on its own value", () => {
  assert.equal(resetMessage("learn"), "Start a new investigation? Your progress, notes and badges will be erased.");
  assert.match(resetMessage("compete"), /^Abandon the session\?.*erased/);
  const d = fs.readFileSync("site/index.html", "utf8").match(/<dialog id="reset"[^>]*aria-labelledby="reset-title"[^]*?<\/dialog>/);
  assert.ok(d, "#reset is a labelled native <dialog>");
  assert.match(d[0], /<button value="" class="quiet" autofocus>Cancel<\/button>\s*<button value="ok">/);
  const ask = fs.readFileSync("site/admin.html", "utf8").match(/<dialog id="ask"[^]*?<\/dialog>/);
  assert.match(ask[0], /<button value="" class="quiet" autofocus>Cancel<\/button>\s*<button value="ok">/);
  // #names: Enter in the field submits the first button, which must be Print
  assert.match(fs.readFileSync("site/index.html", "utf8"), /<dialog id="names"[^]*?<label for="names-input">[^]*?<\/p>\s*<button value="ok">Print/);
  // the browser's own boxes survive only as askDialog's fallbacks, and on no other page
  for (const f of [...fs.readdirSync("site").map(f => "site/" + f), ...fs.readdirSync("site/learn").map(f => "site/learn/" + f)].filter(f => f.endsWith(".js")))
    for (const m of fs.readFileSync(f, "utf8").matchAll(/^.*\b(confirm|prompt|alert)\([^)].*$/gm))
      assert.match(m[0], /askDialog\(/, f + ": " + m[0].trim());
});

test("askDialog resolves with the closing button's value, Escape's stale value cleared, fallback without <dialog>", async () => {
  const p = { textContent: "" };
  const d = { returnValue: "ok", querySelector: () => p, showModal() { assert.equal(this.returnValue, ""); this.returnValue = "ok"; this.onclose(); } };
  assert.equal(await shared.askDialog(d, "Sure?", () => assert.fail("no fallback")), "ok");
  assert.equal(p.textContent, "Sure?");
  await shared.askDialog(d, undefined, () => assert.fail("no fallback"));
  assert.equal(p.textContent, "Sure?", "no text: the dialog keeps its own");
  const esc = { returnValue: "ok", querySelector: () => null, showModal() { this.onclose(); } };
  assert.equal(await shared.askDialog(esc, "x", () => "no"), "");
  assert.equal(await shared.askDialog({ querySelector: () => null }, "x", () => "fallback"), "fallback");
});

test("SQLite's errors get one plain line from the player's words and the tables on screen", () => {
  const T = { police_report: ["id", "date", "place"], interview: ["id", "person_name"] };
  const h = (m, q) => sqliteHelp(m, q, T);
  assert.deepEqual(h('near "Ritz": syntax error', "SELECT * FROM police_report WHERE place = Hotel Ritz"),
    { type: "syntax", why: "SQL stopped at Ritz. If Hotel Ritz is a value, put it in single quotes, as in place = 'Hotel Ritz'." });
  assert.match(h("no such column: Ritz", "SELECT * FROM police_report WHERE place = Ritz").why, /place = 'Ritz'/);
  assert.match(h("no such column: name", "SELECT * FROM interview WHERE name = 'x'").why, /columns are id, person_name\./);
  assert.equal(h("no such table: interviews", "SELECT * FROM interviews").why, "The table is called interview.");
  for (const x of ["interview)", "c++", "(interview"]) assert.ok(h("no such table: " + x, "SELECT * FROM '" + x + "'"), x);   // never throws (R1-8)
  assert.match(h("no such table: police", "SELECT * FROM police report").why, /police_report, written with an underscore/);
  assert.equal(h("no such table: suspects", "SELECT * FROM suspects").why, "There is no table called suspects. The tables on the schema are: police_report, interview.");
  assert.equal(h("no such table: telegrams", "SELECT * FROM telegrams").why.includes("telegram,"), false, "a hidden table is never named");
  assert.doesNotMatch(h("no such table: telegrams", "SELECT * FROM telegrams").why, /The table is called/);
  assert.equal(h('unrecognized token: "\'Ritz"', "SELECT 1 WHERE 'Ritz").type, "unterminated");
  assert.equal(h("incomplete input", "SELECT (1").type, "incomplete");
  assert.match(h('near "FROM": syntax error', "SELECT id, FROM police_report").why, /comma just before FROM/);
  assert.equal(h('near "\u2019": syntax error', "SELECT * FROM police_report WHERE place = \u2018Ritz\u2019").type, "curly_quote");
  assert.equal(h('near "x": syntax error', "SELECT '\u2019' x x").type, "syntax", "a curly quote inside a string is fine");
  assert.equal(h("out of memory", "SELECT 1").type, "other");
  assert.equal(errorHtml("no such table: a<b", null), '<div class="error">no such table: a&lt;b</div>');
  assert.match(errorHtml("e", { why: "<i>" }), /<p class="why">&lt;i&gt;/);
});

test("terminal edges: formatter, colouring, blanking, suggestions, results, comma joins, help lines, date notes", async () => {
  const t = await import("./site/terminal.js");
  // formatSql keeps comments, strings and quoted names whole, uppercases a call written with a space before its bracket,
  // never lets a line comment swallow the next word, and indents a subquery inside a call by its subquery depth only
  assert.equal(formatSql("SELECT a, -- c\n b FROM t"), "SELECT a, -- c\nb\nFROM t");
  assert.equal(formatSql("select lower (x) from t"), "SELECT LOWER (x)\nFROM t");
  assert.equal(formatSql("SELECT 1 /* keep  this */ FROM t"), "SELECT 1 /* keep  this */\nFROM t");
  assert.equal(formatSql("SELECT 1 /* open  end"), "SELECT 1 /* open  end");
  assert.equal(formatSql("SELECT 'it''s', \"x\"\"y\" FROM t"), "SELECT 'it''s', \"x\"\"y\"\nFROM t");
  assert.equal(formatSql("SELECT COALESCE((SELECT a FROM t WHERE b = 1 AND c = 2), 0) FROM u"),
    "SELECT COALESCE((\n  SELECT a\n  FROM t\n  WHERE b = 1\n    AND c = 2\n), 0)\nFROM u");
  assert.equal(highlightSql("SELECT lower (x), 1.5, 'open"),
    '<span class="sql-kw">SELECT</span> <span class="sql-fn">lower</span> (<span class="sql-id">x</span>), <span class="sql-num">1.5</span>, <span class="sql-str">\'open</span>\n');
  assert.match(highlightSql('SELECT "open'), /<span class="sql-str">"open<\/span>/);
  assert.equal(blankLiterals("x = 'ab' AND y = \"cd\""), "x =      AND y =     ");
  assert.deepEqual(t.tablesIn("SELECT 1 FROM  person JOIN\tcab_ride ON 1"), ["person", "cab_ride"]);
  assert.deepEqual(columns({ person: [["id", "INTEGER", 1]] }, ["nope", "person"]), { person: ["id"] });
  // suggestions: aliases resolved to the right table, two spaces allowed, nothing mid-word, in a string or a comment
  const T = { person: ["id", "name"], cab_ride: ["id", "plate"], lift_log: ["id", "floor"] };
  const at = (q, c = q.length) => { const r = suggestSql(q, c, T); return r ? r.items.map(i => i.text) : null; };
  assert.deepEqual(at("SELECT p. FROM person  p", 9), ["id", "name"]);
  assert.deepEqual(at("SELECT p. FROM person AS  p", 9), ["id", "name"]);
  assert.deepEqual(at("SELECT c. FROM person p JOIN cab_ride c", 9), ["id", "plate"]);
  assert.deepEqual(at("SELECT 1 FROM  p"), ["person"], "after FROM, tables only");
  assert.equal(at("SELECT na FROM person", 8), null, "mid-word");
  assert.equal(at("SELECT pl FROM person", 9), null, "only the query's tables give columns");
  assert.deepEqual(at("SELECT i FROM person JOIN cab_ride ON 1", 8).filter(x => x === "id"), ["id"], "a column two tables share, once");
  assert.equal(at("SELECT * FROM person WHERE name = 'pe"), null);
  assert.equal(at("-- pe"), null);
  assert.equal(suggestSql("sel", 3, T).items[0].insert, "select");
  // results, history, the run line
  assert.doesNotMatch(renderResults({ columns: ["a"], values: Array(ROW_CAP).fill([1]) }), /more rows/);
  assert.match(renderResults({ columns: ["a"], values: Array(ROW_CAP + 5).fill([1]) }), /<p class="muted">5 more rows not shown\.<\/p>$/);
  assert.equal(renderResults({ columns: ["a<"], values: [] }), "<table><tr><th>a&lt;</th></tr></table>");
  const st = { history: [] }; pushHistory(st, "a"); pushHistory(st, "a"); pushHistory(st, "b");
  assert.deepEqual(st.history, ["b", "a"]);
  assert.deepEqual([t.runInfo({ error: "x" }), t.runInfo({ res: { values: [1, 2] } }), t.runInfo({ res: null })], ["error", "2 rows", "0 rows"]);
  for (const s of ["SELECT * FROM person  p ,  cab_ride", "SELECT * FROM person AS  p, cab_ride", "SELECT * FROM  person,cab_ride", "SELECT * FROM person p1, cab_ride"])
    assert.ok(cartesian(s), s);
  // help lines
  const h = (m, q) => sqliteHelp(m, q, { ...T, suite: ["id"], address: ["id"] }).why;
  assert.equal(h("no such table: liftlog", "SELECT * FROM liftlog"), "The table is called lift_log.");
  assert.equal(h("no such table: suites", "SELECT * FROM suites"), "The table is called suite.");
  assert.equal(h("no such table: addresses", "SELECT * FROM addresses"), "The table is called address.");
  assert.match(h("no such table: suspects", "SELECT * FROM suspects s"), /^There is no table called suspects\./);
  assert.equal(h("no such column: x", "SELECT x FROM nope JOIN person JOIN cab_ride ON 1"),
    "x is not a column of person, cab_ride, whose columns are person: id, name; cab_ride: id, plate.");
  assert.match(h('near "Ritz": syntax error', "SELECT * FROM person WHERE name = x AND Ritz"), /^SQL stopped reading at Ritz\./, "a keyword ends the value");
  assert.match(h('near "x1": syntax error', "SELECT id, x1 x1"), /^SQL stopped reading at x1\./);
  // date notes: spaces allowed, the YYYYMMDD sentence only for an INTEGER column of that name, never inside a decimal
  const G = { police_report: [["id", "INTEGER", 1], ["date", "INTEGER", 0]], t2: [["day", "TEXT", 0]] };
  assert.match(dateArithmeticNote("SELECT * FROM police_report WHERE date  =  1912 - 05 - 17", G), /as in date = 19120517\.$/);
  assert.equal(dateArithmeticNote("SELECT * FROM t2 WHERE day = 1912-05-17", G), "1912-05-17 without quotes is arithmetic: 1912 minus 5 minus 17, which is 1890.");
  assert.equal(dateArithmeticNote("SELECT * FROM t2 WHERE day = 1912-05-17.5", G), "");
  // the terminal's settings on a database, and its schema reader (a stub db)
  const calls = [], fns = {};
  const db = { run: (s) => calls.push(s), create_function: (n, f) => { fns[n] = f; },
    exec: (s) => s.startsWith("SELECT name") ? [{ values: [["a"]] }] : [{ values: [[0, "id", "INTEGER", 1, null, 1], [1, "x", "TEXT", 0, null, 0]] }] };
  assert.equal(t.terminalDb(db), db);
  assert.deepEqual(calls, ["PRAGMA query_only = 1", "PRAGMA case_sensitive_like = ON"]);
  assert.equal(fns.regexp.length, -1, "any arity");
  assert.equal(fns.regexp("^ab", "ABC"), ilike("^ab", "ABC"));
  assert.deepEqual(t.readSchema(db), { a: [["id", "INTEGER", 1], ["x", "TEXT", 0]] });
});

test("strict edges: the scan behind a parse failure, every cast and LEFT/RIGHT rewrite, ILIKE escapes, ymd bounds", () => {
  const S = { t: [["id", "INTEGER", 1], ["x", "TEXT", 0], ["n", "REAL", 0]] };
  // EXPLAIN is beyond the parser: strictScan still refuses the unmistakable tokens, and debug mode says it could not parse
  const scan = (q) => { const r = strictCheck("EXPLAIN " + q, S); return r && r.anchor; };
  assert.equal(scan("SELECT ifnull(x, 1) FROM t"), "coalesce");
  assert.equal(scan("SELECT printf('%d', id) FROM t"), "sqlite-only");
  assert.equal(scan("SELECT `x` FROM t"), "double-quotes");
  assert.equal(scan("SELECT x FROM t WHERE x == 1"), "double-equals");
  assert.equal(strictCheck("EXPLAIN SELECT x FROM t WHERE x glob 'a'", S).why, "GLOB is not standard SQL: match patterns with LIKE or ILIKE.");
  for (const q of ["SELECT t.ifnull(x) FROM t", "SELECT ifnull FROM t", "SELECT 'glob' FROM t", "SELECT 1"]) assert.equal(scan(q), null, q);
  assert.throws(() => strictCheck("EXPLAIN SELECT 1", S, true), /could not parse: EXPLAIN SELECT 1/);
  for (const [q, want] of [["x::double precision", "CAST(x AS REAL)"], ["x::double", "CAST(x AS DOUBLE)"], ["x::character varying", "CAST(x AS TEXT)"],
    ["x::character", "CAST(x AS TEXT)"], ["n::numeric(5,2)", "CAST(n AS NUMERIC)"], ["x::varchar(20)", "CAST(x AS TEXT)"], ["t.x::int", "CAST(t.x AS INTEGER)"],
    ["'1'::int", "CAST('1' AS INTEGER)"], ["(id + 1)::text", "CAST((id + 1) AS TEXT)"], ["max(id)::text", "CAST(max(id) AS TEXT)"],
    ["CAST(id AS text)::int", "CAST(CAST(id AS text) AS INTEGER)"], ["exists(SELECT 1)::int", "CAST(exists(SELECT 1) AS INTEGER)"],
    ["rank() OVER (ORDER BY id)::text", "CAST(rank() OVER (ORDER BY id) AS TEXT)"], ["count(*) FILTER (WHERE id > 1)::text", "CAST(count(*) FILTER (WHERE id > 1) AS TEXT)"],
    ["LEFT(LEFT(x, 3), 1)", "substr(substr(x, 1, 3), 1, 1)"], ["left (x, 2)", "substr(x, 1, 2)"], ["RIGHT(x, 2)", "substr(x, -(2), 2)"],
    ["left(x, 1, 2)", "left(x, 1, 2)"], ["t.left(x, 2)", "t.left(x, 2)"], ["x::(int)", "x::(int)"], ["'ilike'", "'ilike'"]])
    assert.equal(toSqlite("SELECT " + q + " FROM t"), "SELECT " + want + " FROM t", q);
  assert.deepEqual([ilike("a%", null), ilike(null, "a"), ilike("a!%", "a%", "!"), ilike("a!%", "ab", "!"), ilike("a.c", "abc"), ilike("a/b", "A/B")], [null, null, 1, 0, 0, 1]);
  for (const [v, want] of [["1912-12-31", "19121231"], ["1912-1-1", "19120101"], ["31/12/1912", "19121231"], ["12/13/1912", "19121213"], ["12/12/1912", "19121212"],
    ["x1912-05-18", ""], ["1912-05-18x", ""], ["x18/05/1912", ""], ["18/05/1912x", ""], ["1912-00-10", ""], ["1912-05-00", ""], ["1912-05-32", ""], ["1912-13-01", ""]])
    assert.equal(ymd(v), want, v);
});

// Mutation testing of the tokenizer, parser and analyser (2026-11-03): each line pins one path. [query] runs in debug
// mode and is accepted; [query, "skip"] is beyond the parser (debug throws, the terminal lets SQLite answer); else the
// refusal's anchor, then its error line and its why sentence when given.
test("strict paths: tokenizer, parser and analyser, case by case", () => {
  const S = {
    t: [["id", "INTEGER", 1], ["x", "TEXT", 0], ["n", "REAL", 0], ["d", "INTEGER", 0], ["b", "BOOLEAN", 0], ["v", "", 0]],
    u: [["id", "INTEGER", 1], ["t_id", "INTEGER", 0], ["y", "VARCHAR(10)", 0]],
    w: [["a", "INTEGER", 1], ["c", "INTEGER", 2], ["z", "TEXT", 0]],   // a two-column primary key
    p: [["k", "TEXT", 0], ["m", "TEXT", 0]],                           // no primary key
  };
  const cases = [
    ["SELECT x FROM t /* a == b */"],
    ["SELECT x FROM t /* x == 1"],
    ["SELECT x FROM t -- a == b"],
    ["SELECT [xy] FROM t", "double-quotes", "syntax error at or near \"[\"", "SQL quotes a name with double quotes, not backticks or square brackets: write \"xy\", or the bare name."],
    ["SELECT x FROM t WHERE x = 12.5", "types", "operator does not exist: text = numeric", "x is a text column and 12.5 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT x FROM t WHERE x = .25", "types", "operator does not exist: text = numeric", "x is a text column and .25 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT 1e3 || 1 FROM t", "types", "operator does not exist: numeric || integer", "|| joins text, and 1e3 and 1 are both numbers: add them with +, or make one of them text first, as in CAST(1e3 AS TEXT) || ..."],
    ["SELECT 1e+10 || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT 1e10 || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT x - 1 FROM t #", "skip"],
    ["SELECT \"x\"\"y\" FROM t", "double-quotes", "column \"x\"y\" does not exist", "\"x\"y\" in double quotes is the name of a column, and there is none: a text value takes single quotes, 'x\"y'."],
    ["SELECT x FROM t WHERE x = 'it''s'"],
    ["SELECT n || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT b + 1 FROM t", "types", "operator does not exist: boolean + integer", "b is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN b THEN 1 ELSE 0 END."],
    ["SELECT v + 1 || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT 1;; SELECT 2"],
    ["SELECT 1 SELECT 2", "skip"],
    ["VALUES (1, 'a'), (2, 'b')"],
    ["(SELECT x FROM t) UNION SELECT id FROM t", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the second SELECT (id) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t UNION VALUES (1)", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the second SELECT (column1) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["VALUES (1), (TRUE - 1)", "types", "operator does not exist: boolean - integer", "TRUE is boolean, and - works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN TRUE THEN 1 ELSE 0 END."],
    ["SELECT id FROM t UNION VALUES ('a')"],
    ["SELECT id FROM t UNION VALUES (lower('a'))", "types", "UNION types integer and text cannot be matched", "Column 1 of the first SELECT (id) is integer but column 1 of the second SELECT (column1) is text: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT column1 - 1 FROM (VALUES ('a')) AS v", "types", "operator does not exist: text - integer", "column1 is text, and - works on numbers only: compare text as text, or convert it with CAST(column1 AS INTEGER) when it holds digits."],
    ["SELECT column1 || 1 FROM (VALUES (1)) AS v", "types", "operator does not exist: integer || integer"],
    ["VALUES (zz)"],
    ["WITH t AS (SELECT * FROM t) SELECT x - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["WITH c(k) AS (SELECT x FROM t) SELECT k - 1 FROM c", "types", "operator does not exist: text - integer"],
    ["WITH c AS (SELECT x FROM t) SELECT x - 1 FROM c", "types", "operator does not exist: text - integer"],
    ["WITH c AS MATERIALIZED (SELECT 1) SELECT * FROM c"],
    ["WITH c AS NOT MATERIALIZED (SELECT 1) SELECT * FROM c"],
    ["WITH c(k) AS (SELECT * FROM zz) SELECT k FROM c"],
    ["WITH c(k, m) AS (SELECT x FROM t) SELECT k FROM c"],
    ["WITH c AS (SELECT 1 AS total, 2 AS k) SELECT total, k FROM c"],
    ["WITH RECURSIVE t(k) AS (SELECT 1 UNION ALL SELECT x FROM t) SELECT 1"],
    ["SELECT (WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x - 1 FROM r) SELECT 1) FROM t"],
    ["SELECT x FROM t OFFSET 2"],
    ["SELECT x FROM t LIMIT 1 OFFSET -TRUE", "types", "operator does not exist: - boolean", "TRUE is boolean, and only numbers take a minus sign."],
    ["SELECT x FROM t LIMIT id"],
    ["SELECT (SELECT 1 FROM u LIMIT x - 1) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM t UNION DISTINCT SELECT y FROM u"],
    ["SELECT x FROM t UNION SELECT id FROM t", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the second SELECT (id) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t UNION SELECT y FROM u UNION SELECT id FROM t", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the third SELECT (id) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t UNION SELECT y FROM u UNION SELECT y FROM u UNION SELECT y FROM u UNION SELECT y FROM u UNION SELECT id FROM t", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the 6th SELECT (id) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t UNION SELECT y FROM u ORDER BY x - 1"],
    ["SELECT * FROM zz UNION SELECT 1"],
    ["SELECT DISTINCT ON (x) x FROM t", "skip"],
    ["SELECT ALL x FROM t"],
    ["SELECT rank() OVER w FROM t WINDOW w AS (ORDER BY id), w2 AS (PARTITION BY x)"],
    ["SELECT COUNT(*) OVER w, x FROM t WINDOW w AS ()"],
    ["SELECT x 'my col' FROM t", "double-quotes", "syntax error at or near \"'my col'\"", "A column alias is a name, not a text value: write AS my_col, or AS \"my col\" in double quotes to keep spaces or uppercase letters."],
    ["SELECT x AS 'Total - x' FROM t", "double-quotes", "syntax error at or near \"'Total - x'\"", "A column alias is a name, not a text value: write AS Total_x, or AS \"Total - x\" in double quotes to keep spaces or uppercase letters."],
    ["SELECT x k FROM t ORDER BY k"],
    ["SELECT n * 2 k FROM t WHERE k > 1", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and WHERE is worked out before SELECT, so the name does not exist there yet: repeat the expression itself, n * 2."],
    ["SELECT x \"k\" FROM t"],
    ["SELECT x AS current_date FROM t WHERE current_date > '1'"],
    ["SELECT CURRENT_DATE, CURRENT_TIME, CURRENT_TIMESTAMP FROM t"],
    ["SELECT t.order FROM t"],
    ["SELECT k - 1 FROM (SELECT x FROM t) AS s(k)", "types", "operator does not exist: text - integer"],
    ["SELECT k - 1 FROM (SELECT x AS k FROM t) AS s", "types", "operator does not exist: text - integer"],
    ["SELECT * FROM (VALUES (1)) AS v(k)"],
    ["SELECT * FROM (WITH c AS (SELECT 1) SELECT * FROM c) s"],
    ["SELECT * FROM (SELECT 1)"],
    ["SELECT x FROM (t JOIN u ON u.t_id = t.id)"],
    ["SELECT x - 1 FROM main.t", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM t, u WHERE u.t_id = t.id"],
    ["SELECT y - 1 FROM t, u", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM t NATURAL JOIN u"],
    ["SELECT x FROM t RIGHT JOIN u ON u.t_id = t.id"],
    ["SELECT x FROM t FULL OUTER JOIN u ON u.t_id = t.id"],
    ["SELECT x FROM t LEFT OUTER JOIN u ON u.t_id = t.id"],
    ["SELECT x FROM t INNER JOIN u ON u.t_id = t.id"],
    ["SELECT x FROM t CROSS JOIN u"],
    ["SELECT x FROM t JOIN u USING (id)"],
    ["SELECT x FROM t JOIN u USING (id, x)"],
    ["SELECT 1 FROM \"zz\""],
    ["SELECT 1 FROM \"T\"", "double-quotes", "relation \"T\" does not exist", "Names in double quotes keep their exact case: write t without quotes."],
    ["SELECT x FROM 1", "skip"],
    ["SELECT x FROM where", "skip"],
    ["SELECT x FROM (SELECT * FROM zz) AS s"],
    ["SELECT (SELECT x - 1 FROM (SELECT * FROM zz) AS s) FROM t"],
    ["SELECT x AS k FROM (SELECT * FROM zz) AS s WHERE k = 1"],
    ["SELECT rank() OVER (w ORDER BY id) FROM t WINDOW w AS (PARTITION BY x)"],
    ["SELECT SUM(id) OVER (ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) FROM t"],
    ["SELECT SUM(id) OVER (PARTITION BY x, d ORDER BY id RANGE BETWEEN (1) PRECEDING AND CURRENT ROW) FROM t"],
    ["SELECT rank() OVER (PARTITION BY x - 1) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT rank() OVER (ORDER BY x - 1) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM t ORDER BY x NULLS FIRST, d NULLS LAST"],
    ["SELECT x FROM t ORDER BY x NULLS foo", "skip"],
    ["SELECT x FROM t WHERE x = 'a' OR 1", "boolean", "argument of OR must be type boolean, not type integer", "OR needs a condition that is true or false, and 1 is a number: compare it with something, as in 1 = ... or 1 IS NOT NULL."],
    ["SELECT x FROM t WHERE x != 'a'"],
    ["SELECT x FROM t WHERE b IS TRUE OR b IS NOT FALSE OR b IS UNKNOWN"],
    ["SELECT (x IS NULL) + 1 FROM t", "types", "operator does not exist: boolean + integer", "(x IS NULL) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (x IS NULL) THEN 1 ELSE 0 END."],
    ["SELECT x FROM t WHERE (x - 1) IS NULL", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM t WHERE x IS DISTINCT FROM 1", "types", "operator does not exist: text IS DISTINCT FROM integer", "x is a text column and 1 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT x FROM t WHERE x ISNULL OR x NOTNULL"],
    ["SELECT x FROM t WHERE (x - 1) NOTNULL", "types", "operator does not exist: text - integer"],
    ["SELECT (x ISNULL) + 1 FROM t", "types", "operator does not exist: boolean + integer", "(x ISNULL) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (x ISNULL) THEN 1 ELSE 0 END."],
    ["SELECT x FROM t WHERE x IN (WITH c AS (SELECT 'a') SELECT * FROM c)"],
    ["SELECT x FROM t WHERE id IN (SELECT x FROM t)", "types", "operator does not exist: integer = text", "id is integer and the subquery's column is text: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE id IN (SELECT x, id FROM t)"],
    ["SELECT x FROM t WHERE id IN (SELECT * FROM zz)"],
    ["SELECT x FROM t WHERE x IN (1, 2)", "types", "operator does not exist: text = integer", "x is a text column and 1 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT x FROM t WHERE x IN ()"],
    ["SELECT x FROM t WHERE x MATCH 'a'", "like-ilike", "syntax error at or near \"MATCH\"", "MATCH is not standard SQL: match patterns with LIKE (case-sensitive, % for any run of characters, _ for one) or ILIKE (the same, ignoring case)."],
    ["SELECT x FROM t WHERE x REGEXP 'a'", "like-ilike", "syntax error at or near \"REGEXP\"", "REGEXP is not standard SQL: match patterns with LIKE (case-sensitive, % for any run of characters, _ for one) or ILIKE (the same, ignoring case)."],
    ["SELECT x FROM t WHERE x LIKE 'a!%' ESCAPE '!'"],
    ["SELECT x FROM t WHERE x LIKE 'a' ESCAPE (x - 1)", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM t WHERE x LIKE id", "types", "operator does not exist: text ~~ integer", "LIKE matches text, and id is integer: compare numbers with =, < or BETWEEN instead."],
    ["SELECT x FROM t WHERE b LIKE 'a'", "types", "operator does not exist: boolean ~~ unknown", "LIKE matches text, and b is boolean: compare numbers with =, < or BETWEEN instead."],
    ["SELECT x FROM t WHERE x BETWEEN 1 AND 2", "types", "operator does not exist: text >= integer", "x is a text column and 1 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT x FROM t WHERE id BETWEEN 1 AND x", "types", "operator does not exist: integer <= text", "id is integer and x is text: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE x", "boolean", "argument of WHERE must be type boolean, not type text", "WHERE needs a condition that is true or false, and x is text: compare it with something, as in x = ... or x IS NOT NULL."],
    ["SELECT x FROM t GROUP BY x HAVING x", "boolean", "argument of HAVING must be type boolean, not type text", "HAVING needs a condition that is true or false, and x is text: compare it with something, as in x = ... or x IS NOT NULL."],
    ["SELECT COUNT(*) FILTER (WHERE x) FROM t", "boolean", "argument of FILTER must be type boolean, not type text", "FILTER needs a condition that is true or false, and x is text: compare it with something, as in x = ... or x IS NOT NULL."],
    ["SELECT x / 2 FROM t", "types", "operator does not exist: text / integer", "x is text, and / works on numbers only: compare text as text, or convert it with CAST(x AS INTEGER) when it holds digits."],
    ["SELECT x % 2 FROM t", "types", "operator does not exist: text % integer", "x is text, and % works on numbers only: compare text as text, or convert it with CAST(x AS INTEGER) when it holds digits."],
    ["SELECT -x FROM t", "types", "operator does not exist: - text", "x is text, and only numbers take a minus sign."],
    ["SELECT +x FROM t", "types", "operator does not exist: + text", "x is text, and only numbers take a plus sign."],
    ["SELECT +id FROM t"],
    ["SELECT -b FROM t", "types", "operator does not exist: - boolean", "b is boolean, and only numbers take a minus sign."],
    ["SELECT -id || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT -'5' = 1 FROM t"],
    ["SELECT 1 + x FROM t", "types", "operator does not exist: integer + text", "x is text, and + works on numbers only: compare text as text, or convert it with CAST(x AS INTEGER) when it holds digits."],
    ["SELECT x + 1 FROM t", "types", "operator does not exist: text + integer", "x is text, and + works on numbers only: compare text as text, or convert it with CAST(x AS INTEGER) when it holds digits."],
    ["SELECT b + 1 FROM t", "types", "operator does not exist: boolean + integer", "b is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN b THEN 1 ELSE 0 END."],
    ["SELECT 1 + b FROM t", "types", "operator does not exist: integer + boolean", "b is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN b THEN 1 ELSE 0 END."],
    ["SELECT n + 1 || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT 1 + n || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT id + 1 || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT id + v || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT v + id || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT v + v || 1 FROM t"],
    ["SELECT TRUE || 1 FROM t", "types", "operator does not exist: boolean || integer", "|| joins text, and TRUE is boolean and 1 is integer: make one of them text first, as in CAST(TRUE AS TEXT) || ..."],
    ["SELECT 1 || TRUE FROM t", "types", "operator does not exist: integer || boolean"],
    ["SELECT id || x FROM t"],
    ["SELECT TRUE + 1 FROM t", "types", "operator does not exist: boolean + integer", "TRUE is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN TRUE THEN 1 ELSE 0 END."],
    ["SELECT FALSE + 1 FROM t", "types", "operator does not exist: boolean + integer", "FALSE is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN FALSE THEN 1 ELSE 0 END."],
    ["SELECT (x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT (x COLLATE \"C\") - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT (x - 1, 2) = (1, 2) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT (x, 2) = (1, 2) FROM t"],
    ["SELECT id FROM t WHERE id = , 1)", "skip"],
    ["SELECT id FROM t WHERE id = ?(1)", "skip"],
    ["SELECT x FROM t ORDER BY x COLLATE \"C\""],
    ["SELECT x FROM t ORDER BY x COLLATE \"nocase\""],
    ["SELECT x FROM t ORDER BY x COLLATE RTRIM", "like-ilike", "collation \"rtrim\" for encoding \"UTF8\" does not exist", "COLLATE RTRIM is not standard SQL: to ignore trailing spaces, use rtrim(x) instead."],
    ["SELECT x FROM t ORDER BY lower(x) COLLATE BINARY", "like-ilike", "collation \"binary\" for encoding \"UTF8\" does not exist", "COLLATE BINARY is not standard SQL: text already compares exactly as written, so drop COLLATE BINARY."],
    ["SELECT x FROM t ORDER BY x COLLATE NOCASE", "like-ilike", "collation \"nocase\" for encoding \"UTF8\" does not exist", "COLLATE NOCASE is not standard SQL: to ignore case, compare lower(x) with a lowercase value, or use ILIKE."],
    ["SELECT id::text - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT x::(int) FROM t", "skip"],
    ["SELECT CAST(x AS VARCHAR(10)) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT CAST(x AS DOUBLE PRECISION) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT CAST(x AS INTEGER) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT CAST(id AS CLOB) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT CAST(id AS STRING) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT CAST(x AS FLOAT) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT CAST(x AS DECIMAL) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT CAST(x AS BOOLEAN) + 1 FROM t", "types", "operator does not exist: boolean + integer", "CAST(x AS BOOLEAN) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN CAST(x AS BOOLEAN) THEN 1 ELSE 0 END."],
    ["SELECT CAST(x AS BLOB) + 1 FROM t"],
    ["SELECT (VALUES (1)) || 2 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT (WITH c AS (SELECT 1) SELECT * FROM c) || 2 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT (SELECT id FROM t) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT (SELECT * FROM zz) || 1 FROM t"],
    ["SELECT (SELECT zz.* FROM u) || 1 FROM t"],
    ["SELECT EXISTS (SELECT 1) + 1 FROM t", "types", "operator does not exist: boolean + integer", "EXISTS (SELECT 1) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN EXISTS (SELECT 1) THEN 1 ELSE 0 END."],
    ["SELECT EXISTS (SELECT x - 1 FROM t) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT \"T\".x FROM t", "double-quotes", "column \"x\" does not exist", "Names in double quotes keep their exact case, and \"T\".x matches nothing written that way: drop the quotes, or write the name in lowercase."],
    ["SELECT \"zz\".x FROM t"],
    ["SELECT zz.x FROM t"],
    ["SELECT \"X\" FROM t", "double-quotes", "column \"X\" does not exist", "Names in double quotes keep their exact case, and \"X\" matches nothing written that way: drop the quotes, or write the name in lowercase."],
    ["SELECT zz FROM t"],
    ["SELECT (SELECT u.x - 1 FROM u) FROM t AS u"],
    ["SELECT (SELECT x - 1 FROM u) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT 1 FROM t AS a JOIN t AS b ON a.id = b.id WHERE x = 1"],
    ["SELECT 1 AS x FROM t AS a JOIN t AS b ON a.id = b.id WHERE x = 'a'"],
    ["SELECT x AS k FROM t WHERE zz.k = 'a'"],
    ["SELECT x AS k, k || 'a' FROM t", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and one SELECT item cannot use another item's alias: repeat the expression itself, x."],
    ["SELECT x AS k FROM t ORDER BY k || 'a'", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and ORDER BY accepts an alias only on its own, not inside an expression: repeat the expression itself, x."],
    ["SELECT x AS k, COUNT(*) FROM t GROUP BY k || 'a'", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and GROUP BY accepts an alias only on its own, not inside an expression: repeat the expression itself, x."],
    ["SELECT x AS k FROM t WHERE k = 'a'", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and WHERE is worked out before SELECT, so the name does not exist there yet: repeat the expression itself, x."],
    ["SELECT x AS k, COUNT(*) FROM t GROUP BY x HAVING k = 'a'", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and HAVING is worked out before SELECT, so the name does not exist there yet: repeat the expression itself, x."],
    ["SELECT x AS k FROM t JOIN u ON k = 1", "aliases", "column \"k\" does not exist", "k is a name given in SELECT, and JOIN/ON is worked out before SELECT, so the name does not exist there yet: repeat the expression itself, x."],
    ["SELECT x FROM t JOIN u ON x", "boolean", "argument of JOIN/ON must be type boolean, not type text", "JOIN/ON needs a condition that is true or false, and x is text: compare it with something, as in x = ... or x IS NOT NULL."],
    ["SELECT x FROM t WHERE id = x", "types", "operator does not exist: integer = text", "id is integer and x is text: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE x = id", "types", "operator does not exist: text = integer", "x is text and id is integer: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE 'a' = id", "types", "operator does not exist: text = integer", "id holds numbers and 'a' is quoted text: compare it with a number."],
    ["SELECT x FROM t WHERE '5' = id", "types", "operator does not exist: text = integer", "id holds numbers and '5' is quoted text: drop the quotes, as in id = 5."],
    ["SELECT x FROM t WHERE b = 1", "types", "operator does not exist: boolean = integer", "b is boolean and 1 is integer: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE b = x", "types", "operator does not exist: boolean = text", "b is boolean and x is text: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE b = 't'"],
    ["SELECT x FROM t WHERE 1 = b", "types", "operator does not exist: integer = boolean", "1 is integer and b is boolean: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE x = b", "types", "operator does not exist: text = boolean", "x is text and b is boolean: compare values of the same type, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t WHERE 't' = b"],
    ["SELECT x FROM t WHERE x = 1", "types", "operator does not exist: text = integer", "x is a text column and 1 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT x FROM t WHERE 1 = x", "types", "operator does not exist: integer = text", "x is a text column and 1 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT x FROM t WHERE d = 'a5'", "types", "operator does not exist: integer = text", "d holds numbers and 'a5' is quoted text: compare it with a number."],
    ["SELECT x FROM t WHERE d = '5a'", "types", "operator does not exist: integer = text", "d holds numbers and '5a' is quoted text: compare it with a number."],
    ["SELECT x FROM t WHERE d = '12'", "types", "operator does not exist: integer = text", "d holds numbers and '12' is quoted text: drop the quotes, as in d = 12."],
    ["SELECT x FROM t WHERE d = '1.25'", "types", "operator does not exist: integer = text", "d holds numbers and '1.25' is quoted text: drop the quotes, as in d = 1.25."],
    ["SELECT x FROM t WHERE d = '1912-05-18'", "types", "operator does not exist: integer = text", "d holds dates as numbers written YYYYMMDD, and '1912-05-18' is quoted text: drop the quotes and write it as one number, as in d = 19120518."],
    ["SELECT CASE id WHEN 'a' THEN 1 END FROM t", "types", "operator does not exist: integer = text", "id holds numbers and 'a' is quoted text: compare it with a number."],
    ["SELECT CASE x WHEN 'a' THEN 1 END FROM t"],
    ["SELECT CASE d WHEN 1 THEN 'a' END FROM t"],
    ["SELECT CASE WHEN b THEN id END || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT CASE WHEN b THEN 'a' END - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT CASE WHEN b THEN 'a' ELSE id END || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT CASE WHEN b THEN NULL ELSE x END - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT printf('%d', id) FROM t", "sqlite-only", "function printf(unknown, integer) does not exist", "printf() is not standard SQL: use format() instead."],
    ["SELECT date(d, '+1 day') FROM t", "date-functions", "function date(integer, unknown) does not exist", "date() with a modifier is not standard SQL: use a comparison of the date text, as in d >= 'YYYY-MM-DD', or substr(d, 1, 7) for its year and month instead."],
    ["SELECT MIN(id, d) FROM t", "iif", "function min(integer, integer) does not exist", "With several arguments min() is not standard SQL: write CASE WHEN id < d THEN id ELSE d END."],
    ["SELECT MAX(id, d) FROM t", "iif", "function max(integer, integer) does not exist", "With several arguments max() is not standard SQL: write CASE WHEN id > d THEN id ELSE d END."],
    ["SELECT MAX(id, d, n) FROM t", "iif", "function max(integer, integer, numeric) does not exist", "With several arguments max() is not standard SQL: write CASE WHEN ... THEN ... ELSE ... END."],
    ["SELECT SUM(b) FROM t", "types", "function sum(boolean) does not exist", "b is a condition (true or false), not a number: count where it holds with SUM(CASE WHEN b THEN 1 ELSE 0 END)."],
    ["SELECT SUM(x) FROM t", "types", "function sum(text) does not exist", "SUM works on numbers, and x is text: use COUNT, MIN or MAX on text, or convert digits with CAST(... AS INTEGER)."],
    ["SELECT AVG(x) FROM t", "types", "function avg(text) does not exist", "AVG works on numbers, and x is text: use COUNT, MIN or MAX on text, or convert digits with CAST(... AS INTEGER)."],
    ["SELECT MAX('a') - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT COUNT(DISTINCT x), COUNT(ALL x) FROM t"],
    ["SELECT string_agg(x, ',' ORDER BY x - 1) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT COUNT(*) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT length(x) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT row_number() OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT rank() OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT dense_rank() OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT ntile(2) OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT AVG(id) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT percent_rank() OVER () || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT cume_dist() OVER () || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT ROUND(id) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT ROUND(n) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT ROUND(id, 1) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT SUM(id) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT abs(id) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT MIN(id) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT MAX(n) || 1 FROM t", "types", "operator does not exist: numeric || integer"],
    ["SELECT lag(id) OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT lead(id) OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT first_value(id) OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT last_value(id) OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT nth_value(id, 1) OVER () || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT nth_value(NULL, 1) OVER () || 1 FROM t"],
    ["SELECT COALESCE(NULL, id) || 1 FROM t", "types", "operator does not exist: integer || integer"],
    ["SELECT COALESCE('a', x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT NULLIF(x, 'a') - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT NULLIF(NULL, NULL) - 1 FROM t"],
    ["SELECT lower(x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT upper(x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT trim(x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT ltrim(x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT rtrim(x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT btrim(x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT replace(x, 'a', 'b') - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT substr(x, 1) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT substring(x, 1) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT concat(x, 'a') - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT left(x, 1) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT right(x, 1) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT string_agg(x, ',') - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT format('%s', x) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT random() - 1 FROM t"],
    ["SELECT x, COUNT(*) FROM t GROUP BY (x)"],
    ["SELECT t.x || 'a', COUNT(*) FROM t GROUP BY x || 'a'"],
    ["SELECT x || 'a', COUNT(*) FROM t GROUP BY x||'a'"],
    ["SELECT zz || 'a', COUNT(*) FROM t GROUP BY zz || 'a'"],
    ["SELECT t.id + 1, COUNT(*) FROM t JOIN u ON u.t_id = t.id GROUP BY u.id + 1", "group-by", "column \"t.id\" must appear in the GROUP BY clause or be used in an aggregate function", "Each row of the result is one group, and t.id can hold several values inside a group: add t.id to GROUP BY, or wrap it in an aggregate such as MAX(t.id)."],
    ["SELECT x, (SELECT COUNT(*) FROM u) FROM t"],
    ["SELECT x, COUNT(*) + 1 FROM t", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT x, 1 + COUNT(*) FROM t", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT x, COUNT(*) FROM t", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT x || 'a', COUNT(*) FROM t", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT 1 || x, COUNT(*) FROM t", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT lower(x), COUNT(*) FROM t", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT x, (SELECT u.y FROM u) FROM t GROUP BY x"],
    ["SELECT (SELECT t.x || COUNT(*) FROM u) FROM t"],
    ["SELECT x FROM t ORDER BY COUNT(*)", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so t.x has no single value to show: add GROUP BY t.x for one row per x, or leave t.x out."],
    ["SELECT s.k, COUNT(*) FROM (SELECT x AS k FROM t) AS s", "group-by", "column \"s.k\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so s.k has no single value to show: add GROUP BY s.k for one row per k, or leave s.k out."],
    ["SELECT m, COUNT(*) FROM p GROUP BY k", "group-by", "column \"p.m\" must appear in the GROUP BY clause or be used in an aggregate function", "Each row of the result is one group, and p.m can hold several values inside a group: add p.m to GROUP BY, or wrap it in an aggregate such as MAX(p.m)."],
    ["SELECT z, COUNT(*) FROM w GROUP BY a", "group-by", "column \"w.z\" must appear in the GROUP BY clause or be used in an aggregate function", "Each row of the result is one group, and w.z can hold several values inside a group: add w.z to GROUP BY, or wrap it in an aggregate such as MAX(w.z)."],
    ["SELECT * FROM w GROUP BY a", "group-by", "column \"w.c\" must appear in the GROUP BY clause or be used in an aggregate function", "SELECT * lists every column, but after GROUP BY only the grouped columns and aggregates have one value per group: list those instead of *."],
    ["SELECT x, COUNT(*) FROM t GROUP BY id"],
    ["SELECT * FROM t GROUP BY (id)"],
    ["SELECT zz, COUNT(*) FROM t"],
    ["SELECT t.zz, COUNT(*) FROM t"],
    ["SELECT x FROM t GROUP BY 5", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "Each row of the result is one group, and t.x can hold several values inside a group: add t.x to GROUP BY, or wrap it in an aggregate such as MAX(t.x)."],
    ["SELECT x, COUNT(*) FROM t GROUP BY 1.0", "group-by", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "Each row of the result is one group, and t.x can hold several values inside a group: add t.x to GROUP BY, or wrap it in an aggregate such as MAX(t.x)."],
    ["SELECT x FROM t GROUP BY x HAVING d > 1", "group-by", "column \"t.d\" must appear in the GROUP BY clause or be used in an aggregate function", "Each row of the result is one group, and t.d can hold several values inside a group: add t.d to GROUP BY, or wrap it in an aggregate such as MAX(t.d)."],
    ["SELECT x FROM t HAVING COUNT(*) > 1", "having", "column \"t.x\" must appear in the GROUP BY clause or be used in an aggregate function", "HAVING without GROUP BY makes the whole table one group, so t.x can only appear inside an aggregate: add GROUP BY t.x, or move a row condition to WHERE."],
    ["SELECT t.*, COUNT(*) FROM t JOIN u ON u.t_id = t.id GROUP BY t.id"],
    ["SELECT t.*, COUNT(*) FROM t GROUP BY x", "group-by", "column \"t.id\" must appear in the GROUP BY clause or be used in an aggregate function", "SELECT * lists every column, but after GROUP BY only the grouped columns and aggregates have one value per group: list those instead of *."],
    ["SELECT s.*, COUNT(*) FROM (SELECT * FROM zz) AS s"],
    ["SELECT DISTINCT t.*, x FROM t ORDER BY d"],
    ["SELECT DISTINCT t.* FROM t ORDER BY d"],
    ["SELECT DISTINCT t.*, u.y FROM t JOIN u ON u.t_id = t.id ORDER BY u.t_id", "distinct-order", "for SELECT DISTINCT, ORDER BY expressions must appear in select list", "DISTINCT removes repeated rows before sorting, so u.t_id is gone by then: sort by a column you selected, or use GROUP BY and sort by an aggregate such as MIN(u.t_id)."],
    ["SELECT DISTINCT * FROM t ORDER BY (d)"],
    ["SELECT DISTINCT x FROM t ORDER BY d + 1", "distinct-order", "for SELECT DISTINCT, ORDER BY expressions must appear in select list", "DISTINCT removes repeated rows before sorting, so d + 1 is gone by then: sort by a column you selected, or use GROUP BY and sort by an aggregate such as MIN(d + 1)."],
    ["SELECT DISTINCT x FROM t ORDER BY zz"],
    ["SELECT DISTINCT x FROM t ORDER BY (x)"],
    ["SELECT * FROM (SELECT s.*, 1 FROM (SELECT * FROM zz) AS s) AS q"],
    ["SELECT * FROM t, (SELECT * FROM zz) AS s"],
    ["SELECT x - 1 FROM (SELECT t.* FROM t, (SELECT * FROM zz) AS s) AS q", "types", "operator does not exist: text - integer"],
    ["SELECT s.* FROM (SELECT * FROM zz) AS s"],
    ["SELECT s.* FROM t, (SELECT * FROM zz) AS s"],
    ["SELECT x - 1 FROM (SELECT * FROM t) AS q", "types", "operator does not exist: text - integer"],
    ["SELECT x FROM (SELECT u.* FROM t JOIN u ON u.t_id = t.id) AS q WHERE x = 1"],
    ["SELECT k - 1 FROM (SELECT 'a' AS k) AS q", "types", "operator does not exist: text - integer"],
    ["SELECT x, id IN (SELECT COUNT(*) FROM u) FROM t"],
    ["SELECT x, x IN (SELECT y FROM u), COUNT(*) FROM t GROUP BY x"],
    ["SELECT \"it's\" FROM t", "double-quotes", "column \"it's\" does not exist", "\"it's\" in double quotes is the name of a column, and there is none: a text value takes single quotes, 'it''s'."],
    ["SELECT (x || 'a') - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT (x BETWEEN 'a' AND 'b') + 1 FROM t", "types", "operator does not exist: boolean + integer", "(x BETWEEN 'a' AND 'b') is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (x BETWEEN 'a' AND 'b') THEN 1 ELSE 0 END."],
    ["SELECT (x IN ('a')) + 1 FROM t", "types", "operator does not exist: boolean + integer", "(x IN ('a')) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (x IN ('a')) THEN 1 ELSE 0 END."],
    ["SELECT (id IN (SELECT id FROM u)) + 1 FROM t", "types", "operator does not exist: boolean + integer", "(id IN (SELECT id FROM u)) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (id IN (SELECT id FROM u)) THEN 1 ELSE 0 END."],
    ["SELECT (x LIKE 'a') + 1 FROM t", "types", "operator does not exist: boolean + integer", "(x LIKE 'a') is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (x LIKE 'a') THEN 1 ELSE 0 END."],
    ["SELECT (b AND b) + 1 FROM t", "types", "operator does not exist: boolean + integer", "(b AND b) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (b AND b) THEN 1 ELSE 0 END."],
    ["SELECT (NOT b) + 1 FROM t", "types", "operator does not exist: boolean + integer", "(NOT b) is boolean, and + works on numbers only: a boolean is not a number in standard SQL, so turn it into one with CASE WHEN (NOT b) THEN 1 ELSE 0 END."],
    ["SELECT COALESCE('a', id) - 1 FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT (VALUES (x - 1)) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT x, COUNT(*) FROM (SELECT x FROM t)", "group-by", "column \"x\" must appear in the GROUP BY clause or be used in an aggregate function", "COUNT(*) turns all the rows into one, so x has no single value to show: add GROUP BY x for one row per x, or leave x out."],
    ["WITH c AS (SELECT 1) SELECT * FROM \"C\"", "double-quotes", "relation \"C\" does not exist", "Names in double quotes keep their exact case: write c without quotes."],
    ["SELECT x FROM t UNION SELECT 1 + 1", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the second SELECT is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t UNION SELECT y FROM u UNION SELECT y FROM u UNION SELECT id FROM t", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the fourth SELECT (id) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT x FROM t UNION SELECT y FROM u UNION SELECT y FROM u UNION SELECT y FROM u UNION SELECT id FROM t", "types", "UNION types text and integer cannot be matched", "Column 1 of the first SELECT (x) is text but column 1 of the fifth SELECT (id) is integer: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...)."],
    ["SELECT k FROM (SELECT id, x FROM t) AS s(j, k) WHERE k = 1", "types", "operator does not exist: text = integer", "k is a text column and 1 is a number: write the value as text in single quotes, in the column's own format."],
    ["SELECT rank() OVER (w PARTITION BY x - 1) FROM t WINDOW w AS ()", "types", "operator does not exist: text - integer"],
    ["SELECT rank() OVER (PARTITION BY d, x - 1) FROM t", "types", "operator does not exist: text - integer"],
    ["SELECT x AS current_time FROM t WHERE current_time > '1'"],
    ["SELECT x AS current_timestamp FROM t WHERE current_timestamp > '1'"],
    ["SELECT x || 'a', COUNT(*) FROM t GROUP BY (x || 'a')"],
    ["SELECT COUNT(*) OVER (ORDER BY id", "skip"],
  ];
  for (const [q, anchor, error, why] of cases) {
    if (!anchor) { assert.equal(strictCheck(q, S, true), null, q); continue; }
    if (anchor === "skip") { assert.equal(strictCheck(q, S), null, q); assert.throws(() => strictCheck(q, S, true), /could not parse/, q); continue; }
    const r = strictCheck(q, S);
    assert.ok(r, "refused: " + q);
    assert.equal(r.anchor, anchor, q);
    if (error) assert.equal(r.error, error, q);
    if (why) assert.equal(r.why, why, q);
  }
});

test("date mistakes: a quoted date names the YYYYMMDD number, an unquoted one is arithmetic", () => {
  assert.equal(ymd("1912-05-18"), "19120518"); assert.equal(ymd("18/05/1912"), "19120518"); assert.equal(ymd("05/18/1912"), "19120518");
  assert.equal(ymd("1912-13-01"), ""); assert.equal(ymd("May 18"), "");
  assert.match(strictCheck("SELECT * FROM police_report WHERE date = '1912-05-17'", GAME).why, /YYYYMMDD.*as in date = 19120517\.$/, "built from what was typed");
  assert.equal(strictCheck("SELECT * FROM police_report WHERE date = '1912-05-17'", GAME).anchor, "types", "the rule is unchanged");
  assert.equal(strictCheck("SELECT * FROM police_report WHERE date = 1912-05-17", GAME), null, "valid SQL still runs");
  assert.equal(dateArithmeticNote("SELECT * FROM police_report WHERE date = 1912-05-17", GAME),
    "1912-05-17 without quotes is arithmetic: 1912 minus 5 minus 17, which is 1890. date holds dates as numbers written YYYYMMDD, as in date = 19120517.");
  assert.equal(dateArithmeticNote("SELECT * FROM police_report WHERE place = '1912-05-17'", GAME), "");
  assert.equal(FIRST_QUERY, "SELECT * FROM interview LIMIT 5");
  assert.equal(strictCheck(FIRST_QUERY, GAME), null);
});

test("starterSql: chapter I's first query until a first chapter I run or a solve", () => {
  assert.equal(starterSql(freshState()), FIRST_QUERY);
  assert.equal(starterSql({ ...freshState(), queries: { 1: 1 } }), "");
  assert.equal(starterSql({ ...freshState(), solved: [1] }), "", "a reviewed or later chapter starts empty");
});

test("runSql: one outcome model for every terminal (comma join, refusal, SQLite error, rows, the date note)", () => {
  const T = { police_report: [["id", "INTEGER", 1], ["date", "INTEGER", 0], ["place", "TEXT", 0]], interview: [["id", "INTEGER", 1], ["person_name", "TEXT", 0]] };
  const db = q => ({ exec: sql => { if (/nope/.test(sql)) throw new Error("no such table: nope"); return q; } });
  const cols = columns(T, ["police_report"]);
  assert.deepEqual(cols, { police_report: ["id", "date", "place"] }, "columns() keeps only the tables named");
  const cart = runSql(db([]), "SELECT * FROM police_report, interview", T, cols);
  assert.deepEqual(cart.outcome, { kind: "refused", rule: "cartesian", type: "refused" });
  assert.match(cart.error, /^Two ledgers side by side/);
  assert.match(runSql(db([]), "SELECT * FROM police_report, interview", T, cols, "tables").error, /^Two tables/);
  const ref = runSql(db([]), "SELECT * FROM police_report WHERE place == 'x'", T, cols);
  assert.deepEqual(ref.outcome, { kind: "refused", rule: "double-equals", type: "refused" });
  assert.equal(ref.error, "ERROR: " + ref.strict.error);
  assert.equal(runHtml(ref, ""), strictHtml(ref.strict, ""));
  const bad = runSql(db([]), "SELECT * FROM nope", T, cols);
  assert.deepEqual(bad.outcome, { kind: "error", rule: "", type: "no_table" });
  assert.match(runHtml(bad), /There is no table called nope\. The tables on the schema are: police_report\./, "only the tables passed are named");
  const rows = { columns: ["id"], values: [[1]] };
  assert.deepEqual(runSql(db([rows]), "SELECT id FROM police_report", T, cols), { res: rows, error: null, note: "", outcome: { kind: "ok" } });
  const none = runSql(db([]), "SELECT * FROM police_report WHERE date = 1912-05-17", T, cols);
  assert.equal(none.res, null);
  assert.match(none.note, /^1912-05-17 without quotes is arithmetic/);
  assert.match(runHtml(none), /No rows\.<\/p><p class="muted">1912-05-17/);
  assert.equal(blankLiterals("a 'b' \"c\" -- d\ne /* f */"), "a             \ne        ", "strings, names and comments blanked in place");
});

test("the four terminals share one run pipeline and one editor", () => {
  for (const f of ["site/app.js", "site/onboarding.js", "site/learn/exercises.js", "site/learn/tasks.js"]) {
    const src = fs.readFileSync(f, "utf8");
    assert.match(src, /\brunSql\(/, f + " runs through runSql");
    assert.match(src, /\bwireEditor\(/, f + " wires its box with wireEditor");
    for (const own of ["strictCheck(", "sqliteHelp(", "cartesian(", "dateArithmeticNote(", "formatSql(", "wireSuggest("])
      assert.ok(!src.includes(own), f + " calls " + own + " itself");
    assert.ok(!/\.innerHTML = highlightSql/.test(src), f + " colours the box itself");
  }
  assert.ok(!fs.readFileSync("site/learn/exercises.js", "utf8").includes("app.js"), "the handbook never loads the game");
});

test("migrateSave: an old save gets every field and its onboarding step; a fresh one starts at the prologue", () => {
  assert.deepEqual(migrateSave({}), freshState());
  const old = { solved: [], totalQueries: 0, prologue: "skip", tour: false };
  assert.equal(migrateSave(old).onboarding, "tour");
  assert.ok(!("prologue" in migrateSave(old)) && !("tour" in migrateSave(old)));
  assert.equal(migrateSave({ ...old, tour: true }).onboarding, "done");
  assert.equal(migrateSave({ solved: [1, 2], prologue: "" }).onboarding, "done", "played before the prologue: never offered it");
  assert.equal(migrateSave({ solved: [], totalQueries: 4 }).onboarding, "done");
  assert.equal(migrateSave({ solved: [], totalQueries: 0, prologue: "" }).onboarding, "prologue");
  assert.equal(migrateSave({ solved: [3] }).introduced, null, "no introduced yet: the first look seeds it");
  assert.deepEqual(migrateSave({ solved: [3] }).cracked, {}, "every field of freshState");
  assert.equal(migrateSave({ onboarding: "tour", prologue: "done" }).onboarding, "tour", "a new save keeps its step");
  assert.equal(migrateSave({ onboarding: "tour", solved: [] }).onboarding, "tour", "a saved step is never recomputed");
  assert.equal(migrateSave({ badges: ["a", "b", "c"], badgesSeen: 1 }).badgesSeen, 1, "a save's own badgesSeen is kept");
  const f = freshState();
  assert.ok(!f.extraSeen && !f.extraSeen2 && !f.closedSeen && !f.part2 && !f.over, "a fresh game has seen no ending and no close");
});

test("GA feature names are literals the monitor lists", async () => {
  const monitor = await import("./site/monitor.js");
  const names = f => [...fs.readFileSync(f, "utf8").matchAll(/useFeature\(\s*([^,)]+)/g)].map(m => m[1].trim());
  const check = (files, known) => {
    for (const f of files) for (const n of names(f)) {
      const lits = n.split("?").pop().match(/"[^"]*"/g) || [];   // a name, or a ternary picking one: never built by concatenation
      assert.ok(lits.length && !n.includes("+"), f + ": a literal name, not " + n);
      for (const l of lits) assert.ok(JSON.parse(l) in known, f + ": " + l + " is not listed in monitor.js");
    }
  };
  check(["site/app.js", "site/endings.js", "site/onboarding.js", "site/ui.js", "site/terminal.js", "site/badges.js", "site/suspects.js", "site/state.js", "site/account.js"], monitor.GAME_FEATURES);
  check(fs.readdirSync("site/learn").filter(f => f.endsWith(".js")).map(f => "site/learn/" + f), monitor.HANDBOOK_FEATURES);
});

// --- Onboarding (owner, 2026-10-25): the clerk's first morning, chapter I's callouts, the landing warm-up, the share line.
test("prologue: learn mode's first visit only, and its three steps work on the invented book, in every language", async () => {
  const s = freshState();
  assert.equal(onb.prologueOn(s), true);
  assert.equal(onb.prologueOn({ ...s, mode: "compete" }), false, "never in compete");
  assert.equal(onb.prologueOn({ ...s, onboarding: "tour" }), false, "shown once");
  assert.equal(onb.prologueOn({ ...s, totalQueries: 3 }), false, "not for a game already under way");
  assert.equal(onb.tourOn(s), false, "the callouts come after the prologue");
  assert.equal(onb.tourOn({ ...s, onboarding: "tour" }), true);
  assert.equal(onb.tourOn({ ...s, onboarding: "done" }), false);
  assert.equal(onb.tourOn({ ...s, onboarding: "tour", mode: "compete" }), false);
  const where = onb.PROLOGUE_QUERY + " " + onb.PROLOGUE_WHERE;   // what phones' Type it for me writes
  assert.equal(strictCheck(onb.PROLOGUE_QUERY, onb.PROLOGUE_SCHEMA), null);
  assert.equal(strictCheck(where, onb.PROLOGUE_SCHEMA), null);
  assert.ok(onb.PROLOGUE_STEPS[1].includes("WHERE found_in = 'Garden'"), "step 2 says what to filter");
  const all = { columns: ["id", "item", "found_in", "day"], values: onb.PROLOGUE_ROWS };
  const garden = { ...all, values: onb.PROLOGUE_ROWS.filter(r => r[2] === "Garden") };
  assert.equal(onb.prologueAdvance(0, all), 1);
  assert.equal(onb.prologueAdvance(0, null), 0);
  assert.equal(onb.prologueAdvance(1, all), 1, "the whole book again does not move on");
  assert.equal(onb.prologueAdvance(1, garden), 2);
  for (const a of ["birdcage", "A birdcage", "Bird cage", "the BIRDCAGE"]) assert.ok(onb.prologueAnswer(a), a);
  for (const a of ["umbrella", "5", ""]) assert.ok(!onb.prologueAnswer(a), a);
  assert.equal(onb.prologueBook("en").rows, onb.PROLOGUE_ROWS, "English unchanged");
  assert.equal(onb.prologueBook("de"), onb.prologueBook("en"), "a language without a book reads the English one");
  const SAY = { fr: [["cage à oiseaux", "une cage a oiseaux", "La CAGE"], ["parapluie", "canne"]], es: [["jaula", "una Jaula", "JAULA"], ["paraguas", "birdcage"]] };
  for (const l of ["fr", "es"]) {
    const b = onb.prologueBook(l), cell = b.where.match(/'([^']+)'/)[1];
    assert.equal(b.rows.length, onb.PROLOGUE_ROWS.length, l);
    assert.equal(strictCheck(onb.PROLOGUE_QUERY + " " + b.where, onb.PROLOGUE_SCHEMA), null, l);
    assert.ok(/^[A-Z]/.test(cell), l + ": no accented first letter to type");
    const lone = b.rows.filter(r => r[2] === cell);
    assert.equal(lone.length, 1, l + ": the filter leaves one row");
    assert.equal(lone[0][1], b.item);
    const book = { columns: ["id", "item", "found_in", "day"], values: b.rows };
    assert.equal(onb.prologueAdvance(0, book, l), 1);
    assert.equal(onb.prologueAdvance(1, { ...book, values: lone }, l), 2);
    assert.equal(onb.prologueAdvance(1, { ...book, values: lone }, "en"), 1, "the English check does not take the French row");
    const step2 = (await import(`./site/i18n/${l}.js`)).default[onb.PROLOGUE_STEPS[1]];
    assert.ok(step2.includes(b.where), l + ": step 2's translation names the language's WHERE");
    for (const a of SAY[l][0]) assert.ok(onb.prologueAnswer(a, l), l + " " + a);
    for (const a of SAY[l][1]) assert.ok(!onb.prologueAnswer(a, l), l + " " + a);
  }
  const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8"));
  const names = data.cast.flatMap(c => c.name.toLowerCase().split(" ")).filter(w => w.length > 3);
  const words = onb.PROLOGUE_ROWS.flat().join(" ").toLowerCase() + " " + onb.PROLOGUE_STEPS.join(" ").toLowerCase();
  for (const n of names) assert.ok(!words.includes(n), "no cast name in the prologue: " + n);
  const html = fs.readFileSync("site/index.html", "utf8");
  for (const id of ["prologue", "prologue-sql", "prologue-run", "prologue-results", "prologue-answer", "prologue-input", "prologue-submit", "prologue-done", "prologue-skip", "prologue-step", "prologue-type"])
    assert.ok(html.includes('id="' + id + '"'), id);
  assert.ok(html.includes("Skip, I know SQL"));
});
test("callouts point at parts of the page, never at a table", () => {
  const html = fs.readFileSync("site/index.html", "utf8");
  const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8"));
  const tables = data.chapters.flatMap(c => c.tables);
  assert.ok(onb.CALLOUTS.length >= 3 && onb.CALLOUTS.length <= 4);
  for (const [sel, text] of onb.CALLOUTS) {
    const id = sel.match(/#([\w-]+)/)?.[1], cls = sel.match(/\.([\w-]+)$/)?.[1];
    assert.ok(id ? html.includes('id="' + id + '"') : html.includes('class="' + cls + '"'), sel);
    for (const t of tables) assert.ok(!text.toLowerCase().includes(t), text + " names " + t);
  }
  assert.equal(calloutLeft({ left: 300 }, 200, 390), 182, "kept inside the viewport");
  assert.equal(calloutLeft({ left: -20 }, 200, 390), 8);
  assert.equal(calloutLeft({ left: 50 }, 200, 1200), 50);
  // phones: the tour follows the stacked page down and ends on Run; desktop keeps its order
  assert.equal(onb.tourSteps(false), onb.CALLOUTS);
  assert.deepEqual(onb.tourSteps(true).map(s => s[0]), ["#objective", "#erd", "#board", "#btn-run"]);
  assert.ok(onb.tourSteps(true).every(s => !s[1].includes("Ctrl")), "no keyboard shortcut on a phone");
  assert.ok(onb.CALLOUTS.some(s => s[1].includes("Ctrl+Enter")), "desktop keeps it");
  // phones: the last box (Run) carries Run it; nothing else changes, and desktop never gets it
  const phone = onb.tourSteps(true, true);
  assert.deepEqual(phone.at(-1), [...onb.tourSteps(true).at(-1), "Run it"]);
  assert.deepEqual(phone.slice(0, -1), onb.tourSteps(true).slice(0, -1));
  assert.ok(onb.tourSteps(true).every(s => s.length === 2) && onb.tourSteps(false, false).every(s => s.length === 2));
  assert.ok(onb.tourSteps(false, true).every(s => s.length === 2), "a last box that is not Run gets no Run it");
});
test("phones: curly quotes from a phone keyboard become straight, one character for one", () => {
  const typed = "SELECT * FROM interview WHERE person_name = ‘Duroc’ OR x = “y”";
  assert.equal(straightQuotes(typed), "SELECT * FROM interview WHERE person_name = 'Duroc' OR x = \"y\"");
  assert.equal(straightQuotes(typed).length, typed.length, "the caret stays");
  assert.match(fs.readFileSync("site/terminal.js", "utf8"), /CURLY\.test\(ta\.value\) && globalThis\.matchMedia\?\.\(PHONE\)/, "phones only");
});
test("phones: scroll only to what is off screen; long cells wrap, short ones do not", () => {
  assert.equal(offScreen({ top: 10, bottom: 300 }, 844), false);
  assert.equal(offScreen({ top: -5, bottom: 300 }, 844), true);
  assert.equal(offScreen({ top: 700, bottom: 900 }, 844), true);
  const html = renderResults({ columns: ["id", "date", "text"], values: [[2127, "1912-05-18", "x".repeat(LONG_CELL + 1)]] });
  assert.equal((html.match(/<td class="long">/g) || []).length, 1);
  const css = fs.readFileSync("site/style.css", "utf8"), phone = css.slice(css.indexOf("@media (max-width: 900px) {\n  .masthead"));
  assert.match(phone, /\.results td\.long \{ white-space: normal; min-width: 22ch/, "a phone cell is no two-word ribbon (R5-5)");
  assert.match(css, /^\.results td\.long \{ white-space: normal; min-width: 24ch; \}$/m, "a long cell wraps on a desktop too (R5-4)");
  assert.match(css, /@media \(max-width: 900px\), \(pointer: coarse\) \{\n  #sql, #prologue-sql, \.task-sql, \.sql-hl \{ font-size: 16px; \}/, "box and overlay grow together");
});
test("layout review R5: mid widths, corners, links, night first paint, overlays", () => {
  const css = fs.readFileSync("site/style.css", "utf8");
  const block = q => { const i = css.indexOf("@media " + q + " {"); assert.ok(i >= 0, q); return css.slice(i, css.indexOf("\n}", i)); };
  assert.match(block("(min-width: 901px) and (max-width: 1199px)"), /grid-template-areas: "term story" "erd story"/, "two columns between the phone and the desktop (R5-1)");
  assert.match(block("(min-width: 901px) and (max-width: 1050px)"), /\.feedback-corner \.btn-text.*display: none/, "icon-only corners over the masthead title (R5-2)");
  assert.match(block("(min-width: 901px) and (max-width: 1320px)"), /#landing:not\(\[hidden\]\)/, "and on the landing card (R5-2)");
  assert.match(css, /^a \{ color: inherit; \}$/m, "no browser blue (R5-11)");
  assert.doesNotMatch(css.slice(0, css.indexOf("a { color: inherit")), /transition: background \.8s, color \.8s/, "no text fade behind the surfaces (R5-13)");
  for (const f of ["site/index.html", "site/fr/index.html", "site/es/index.html"]) {
    const head = fs.readFileSync(f, "utf8").split("</head>")[0];
    assert.match(head, /<script>\(function \(\) \{ try \{ var m = localStorage\.getItem\("ritz\.theme"\)/, f + ": the stored edition before the first paint (R5-13)");
  }
  assert.equal((fs.readFileSync("site/endings.js", "utf8").match(/el\.hidden = false; el\.scrollTop = 0;/g) || []).length, 2, "both extra editions open at the top (R5-3)");
  assert.match(fs.readFileSync("site/app.js", "utf8"), /\n  wireOverlays\(\);/, "boot wires the panels (R5-7, R5-8)");
  // Tab inside an open panel: wraps at either end, enters from outside, leaves the browser's own moves alone
  assert.equal(trapTarget(2, 3, false), 0); assert.equal(trapTarget(-1, 3, false), 0); assert.equal(trapTarget(0, 3, false), null);
  assert.equal(trapTarget(0, 3, true), 2); assert.equal(trapTarget(-1, 3, true), 2); assert.equal(trapTarget(1, 3, true), null);
  assert.equal(trapTarget(-1, 0, false), null);
});
test("exercises tour: the game's callouts on the workbench, no solution, its GA features listed", async () => {
  const ex = await import("./site/learn/exercises.js"), monitor = await import("./site/monitor.js");
  const html = fs.readFileSync("site/learn/exercises.html", "utf8");
  const bench = html.slice(html.indexOf('id="workbench"'), html.indexOf('id="ex-static"'));
  assert.equal(ex.TOUR_STORE, "ritz.exercises.tour");
  assert.ok(ex.EX_CALLOUTS.length >= 4 && ex.EX_CALLOUTS.length <= 5);
  for (const [sel, text] of ex.EX_CALLOUTS) {
    const id = sel.match(/#([\w-]+)/)?.[1], cls = sel.match(/\.([\w-]+)$/)?.[1];
    assert.ok(id ? bench.includes('id="' + id + '"') : bench.includes('class="' + cls), sel);
    assert.ok(!/SELECT|FROM|WHERE|JOIN/.test(text), "no SQL in a callout: " + text);
  }
  assert.ok("tour_done" in monitor.HANDBOOK_FEATURES && "tour_skip" in monitor.HANDBOOK_FEATURES);
  assert.equal(typeof showCallouts, "function");
});
test("landing warm-up line links the handbook's first warm-up exercise; terminal hints mention Tab", () => {
  const html = fs.readFileSync("site/index.html", "utf8"), ex = fs.readFileSync("site/learn/exercises.html", "utf8");
  const slug = html.match(/class="landing-warmup"><strong>New to SQL\?<\/strong> <a href="learn\/exercises\.html#([\w-]+)"/)[1];
  const first = ex.split('<h2 data-level="warm-up">Warm-up</h2>')[1].match(/class="exercise" id="([\w-]+)"/)[1];
  assert.equal(slug, first);
  assert.match(html, /<kbd>Ctrl<\/kbd><span class="plus">\+<\/span><kbd>Enter<\/kbd> run<\/span><span class="kgrp"><kbd>Tab<\/kbd> complete/);
  assert.match(ex, /<kbd>Ctrl<\/kbd><span class="plus">\+<\/span><kbd>Enter<\/kbd> run<\/span><span class="kgrp"><kbd>Tab<\/kbd> complete/);
});
test("share line: rank and count only, X and LinkedIn links carry the site", () => {
  const t = shareText(rank(25), 140);
  assert.equal(t, "I solved The Ritz Affair, a free SQL detective game, as Ganimard himself in 140 queries.");
  const l = shareLinks(t);
  assert.ok(l.x.startsWith("https://x.com/intent/post?text=") && l.x.includes(encodeURIComponent(t)) && l.x.endsWith(encodeURIComponent(SHARE_URL)));
  assert.equal(l.linkedin, "https://www.linkedin.com/sharing/share-offsite/?url=" + encodeURIComponent("https://alephb.uk/ritz-affair/"));
  const h = shareHtml(t);
  for (const n of ["x", "linkedin", "copy", "native"]) assert.ok(h.includes('data-net="' + n + '"'), n);
  assert.ok(h.includes('aria-label="Share on X"') && h.includes('aria-label="Share on LinkedIn"') && (h.match(/<svg class="logo"/g) || []).length === 2, "X and LinkedIn as named logos");
  assert.ok(!/&(?!amp;)/.test(h), "ampersands escaped in the markup");
});

// --- The deploy's cache-busting (version_site.mjs, run by pages.yml on the built site/) ---------------------
test("version_site.mjs: every local script, stylesheet and relative import carries the commit; each module has one URL", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "ritz-v-")), out = path.join(tmp, "site");
  try {
    fs.cpSync("site", out, { recursive: true, filter: (f) => !path.extname(f) || /\.(html|js|css)$/.test(f) });
    execFileSync("node", ["version_site.mjs", "abc1234", out]);
    const files = fs.readdirSync(out, { recursive: true }).filter((f) => /\.(html|js)$/.test(f)).map((f) => f.split(path.sep).join("/"));
    const read = (f) => fs.readFileSync(path.join(out, f), "utf8");
    const refs = (f) => f.endsWith(".html")
      ? [...read(f).matchAll(/\b(?:src|href)="([^"#]+\.(?:js|css)(?:\?[^"]*)?)"/g)].map((m) => m[1]).filter((u) => !/^([a-z]+:|\/)/i.test(u))
      : [...read(f).matchAll(/(?:\bfrom\s*|\bimport\s*\(?\s*)"(\.\.?\/[^"]+)"/g)].map((m) => m[1]);
    for (const f of files) for (const u of refs(f)) assert.match(u, /\.(js|css)\?v=abc1234$/, f + ": " + u);
    // Walk each page's module graph as a browser would: every URL is versioned, and one path never has two URLs.
    const importers = new Set();
    for (const page of files.filter((f) => f.endsWith(".html"))) {
      const seen = new Map();
      const walk = (from, u) => {
        const url = new URL(u, "https://x.invalid/" + from), p = url.pathname.slice(1);
        assert.equal(url.search, "?v=abc1234", page + ": " + p + " reached from " + from);
        assert.ok(!seen.has(p) || seen.get(p) === url.href, page + ": two URLs for " + p);
        if (seen.has(p) || !p.endsWith(".js")) return;
        seen.set(p, url.href);
        assert.ok(files.includes(p), page + ": " + p + " exists");
        for (const d of refs(p)) { importers.add(p); walk(p, d); }
      };
      for (const u of refs(page)) walk(page, u);
      if (page === "learn/exercises.html") {
        for (const m of ["stats.js", "terminal.js", "strict.js", "ui.js", "shared.js", "learn/handbook.js", "learn/exercises.js"]) assert.ok(seen.has(m), "exercises.html runs " + m);
        assert.ok(!seen.has("app.js"), "exercises.html never loads the game");
      }
    }
    // every module that imports another was reached from a page and checked above
    const withImports = files.filter((f) => f.endsWith(".js") && refs(f).length);
    assert.deepEqual([...importers].sort(), withImports.sort());
    assert.ok(withImports.length >= 7);
    // theme.js stays a classic script in <head>, no defer: the stored edition is set before the first paint.
    assert.match(read("learn/index.html").split("</head>")[0], /<script src="theme\.js\?v=abc1234"><\/script>/);
    assert.match(read("learn/index.html"), /href="\.\.\/style\.css\?v=abc1234"/);
    assert.match(fs.readFileSync("site/app.js", "utf8"), /from "\.\/stats\.js";/, "the source tree is left alone");
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
});

test("feedback form: the payload follows feedback_script.gs's rules, the page is the path alone", async () => {
  const fb = await import("./site/feedback.js");
  assert.equal(fb.pagePath({ pathname: "/learn/like.html", search: "?board=secret" }), "/learn/like.html");
  assert.deepEqual(JSON.parse(fb.feedbackPayload("  Nice game ", " a@b.co ", "/").body), { message: "Nice game", email: "a@b.co", page: "/" });
  assert.ok(fb.feedbackPayload("   ", "", "/").error);
  assert.ok(fb.feedbackPayload("x".repeat(2001), "", "/").error);
  assert.ok(fb.feedbackPayload("x".repeat(2000), "", "/").body);
  assert.ok(fb.feedbackPayload("hi", "not an email", "/").error);
  const mac = fb.clientContext({ userAgent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36", language: "fr-FR", maxTouchPoints: 0 },
    { innerWidth: 1400, innerHeight: 900, devicePixelRatio: 2, screen: { width: 1512, height: 982 } }, { chapter: 3 });
  assert.deepEqual([mac.device, mac.os, mac.browser, mac.touch, mac.window, mac.screen, mac.language, mac.chapter], ["desktop", "macOS", "Chrome 141", "no", "1400x900", "1512x982", "fr-FR", "3"]);
  const iphone = fb.clientContext({ userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1", maxTouchPoints: 5 }, {});
  assert.deepEqual([iphone.device, iphone.os, iphone.browser], ["mobile", "iOS", "Safari 18"]);
  const win = fb.clientContext({ userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0" }, {});
  assert.deepEqual([win.os, win.browser], ["Windows", "Edge 141"]);
  assert.deepEqual(JSON.parse(fb.feedbackPayload("hi", "", "/", { os: "macOS" }).body).ctx, { os: "macOS" });
  assert.ok(!/pseudo|team|answer|query/i.test(Object.keys(mac).join(" ")), "never the pseudo, answers or queries");
});

test("Hint: learn nests a closed Where to look, escaped, table names as schema links; compete has none", () => {
  for (const ch of data.chapters) {
    const h = objectiveHtml("Find it.", "Answer:", "x", ch);
    assert.ok(/<details class="muted chapter-tools"><summary>Hint<\/summary>[\s\S]*<details class="hint-where"><summary>Where to look<\/summary><div>[\s\S]*<\/div><\/details><\/details>$/.test(h), "chapter " + ch.n);
    for (const t of ch.tables) assert.ok(h.includes('<button type="button" class="table-link" data-table="' + t + '"><code>' + t + "</code></button>"));
    assert.ok(!h.includes("`"), "every backticked name became a link");
  }
  const evil = objectiveHtml("o", "A:", "v", { construct: "C", tables: ["t"], where: "<img src=x> & `person` \"q\"" });
  assert.ok(evil.includes("&lt;img src=x&gt; &amp; ") && !evil.includes("<img") && evil.includes('data-table="person"'), "escaped first");
  const compete = { ...data.chapters[0] }; delete compete.where;
  const c = objectiveHtml("o", "A:", "v", compete);
  assert.ok(c.includes("chapter-tools") && !c.includes("hint-where") && !c.includes("Where to look"));
  assert.deepEqual(freshState().hintsWhere, [], "hint_where once per chapter, kept in the saved state");
});

test("replayPart: the two part badges replay their film once earned, no other badge, never an unearned one", () => {
  assert.equal(replayPart("Gare du Nord", ["Gare du Nord"]), 1);
  assert.equal(replayPart("Ganimard", ["Gare du Nord", "Ganimard"]), 2);
  assert.equal(replayPart("Ganimard", ["Gare du Nord"]), 0);
  for (const [name] of BADGES) if (name !== "Gare du Nord" && name !== "Ganimard") assert.equal(replayPart(name, BADGES.map(b => b[0])), 0, name);
  assert.ok(BADGES.some(b => b[0] === "Gare du Nord") && BADGES.some(b => b[0] === "Ganimard"));
});

test("unseenBadges: badges earned since the panel was opened; an older save starts with none unseen", () => {
  const s = { ...freshState(), badges: ["A", "B", "C"], badgesSeen: 1 };
  assert.equal(unseenBadges(s), 2);
  assert.equal(unseenBadges({ ...s, badgesSeen: 3 }), 0);
  assert.equal(unseenBadges(migrateSave({ badges: ["A", "B"], solved: [1] })), 0);
  assert.equal(unseenBadges(freshState()), 0);
});

test("chapter I in two steps: the date (any usual spelling, never the 17th), then the report", async () => {
  const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8")), ch1 = data.chapters[0], st = ch1.step1;
  assert.ok(st && data.chapters.slice(1).every(c => !c.step1), "only chapter I has a step");
  for (const t of ["1912-05-18", "19120518", "18/05/1912", "18.05.1912", "05/18/1912", "18 May 1912", "May 18, 1912", "18th May",
                   "Saturday 18 May 1912", "Saturday, the 18th of May 1912", "samedi 18 mai 1912", "18 mai",
                   "18", "le 18", "samedi 18", "el 18", "el día 18", "sábado 18", "la madrugada del 18", "18/05/12"])
    assert.ok(st.answer_sha256.includes(await sha256(normalise(t))), "step 1 accepts " + t);
  for (const t of ["1912-05-17", "17 May 1912", "Friday the 17th of May 1912", "19120519", "2127", "19"])
    assert.ok(!st.answer_sha256.includes(await sha256(normalise(t))), "step 1 refuses " + t);
  assert.ok(!("decoys" in st) && !JSON.stringify(st).includes("17 may"), "the 17th ships hashed only");
  for (const t of ["17 May 1912", "1912-05-17", "19120517", "Friday the 17th of May 1912", "17th of May", "the night of the 17th", "17", "le 17", "el 17", "viernes 17"])
    assert.ok(st.eve_sha256.includes(await sha256(normalise(t))), "the 17th gets its own reply: " + t);
  for (const h of st.answer_sha256) assert.ok(!st.eve_sha256.includes(h), "no accepted spelling reads as the 17th");
  assert.ok(!/18|saturday|samedi/i.test(EVE_REPLY) && /17th/.test(EVE_REPLY), "the 17th's reply never gives the 18th");
  assert.ok(!/next|following|tomorrow|after midnight|morning|later|day after/i.test(EVE_REPLY), "nor implies the next day");
  assert.equal(EVE_REPLY, "The 17th is when the night began, clerk, not where the police filed it. Mr. Duroc knows the hour: read him.", "the owner's wording, 2026-10-31");
  assert.ok(!/18|saturday|samedi/i.test(st.objective + st.answer_form + st.where + ch1.story + ch1.objective), "nothing hands the date out");
  const fresh = freshState();
  assert.equal(stepOn(fresh, ch1), st);
  assert.equal(stepOn(migrateSave({ solved: [], queries: { 1: 4 }, totalQueries: 4 }), ch1), st, "an old save mid-chapter I starts at step 1");
  assert.equal(stepOn(migrateSave({ solved: [1], answers: { 1: "2127" } }), ch1), null, "chapter I solved: no step");
  assert.equal(stepOn({ ...fresh, step1: "18 May 1912" }, ch1), null);
  assert.equal(stepOn(fresh, data.chapters[1]), null);
  const dated = { ...fresh, step1: "18 May 1912" }, h = async t => sha256(normalise(t));
  assert.equal(answerVerdict(await h("18 May 1912"), ch1, fresh), "step");
  assert.equal(answerVerdict(ch1.answer_sha256[0], ch1, fresh), "early", "the report before the date");
  assert.equal(answerVerdict(await h("17 May 1912"), ch1, fresh), "eve");
  assert.equal(answerVerdict(await h("nobody"), ch1, fresh), "wrong");
  assert.equal(answerVerdict(ch1.answer_sha256[0], ch1, dated), "solve");
  assert.equal(answerVerdict(await h("17 May 1912"), ch1, dated), "wrong", "the 17th is only the eve at step 1");
  assert.equal(answerVerdict(await h("18 May 1912"), ch1, dated), "wrong");
  assert.equal(answerVerdict(data.chapters[1].answer_sha256[0], data.chapters[1], { ...dated, solved: [1] }), "solve");
  const s1 = currentObjectiveHtml(ch1, fresh), s2 = currentObjectiveHtml(ch1, { ...fresh, step1: "18 May 1912" });
  assert.ok(s1.includes(st.objective) && s1.includes(st.answer_form) && !s1.includes("Date of the theft:"));
  assert.ok(s2.includes(ch1.objective) && s2.includes("<b>Date of the theft:</b> 18 May 1912") && s2.indexOf("Date of the theft") < s2.indexOf("Hint"));
  assert.equal(boardCardsHtml(fresh, data.chapters), "");
  const mid = boardCardsHtml({ ...fresh, step1: "18 May 1912" }, data.chapters);
  assert.ok(mid.includes("Date of the theft") && mid.includes("18 May 1912") && !mid.includes("data-n"), "the date on its own card, not a review link");
  const done = boardCardsHtml({ ...fresh, step1: "18 May 1912", solved: [1], answers: { 1: "2127" } }, data.chapters);
  assert.equal((done.match(/class="card"/g) || []).length, 1);
  assert.ok(done.includes('data-n="1"') && done.includes("Police report") && done.includes('<span class="card-step">Date of the theft: 18 May 1912</span>'));
  for (const n of [1, 2, 3, 4, 5]) if (fs.existsSync("site/season-" + n + ".json")) assert.ok(!JSON.parse(fs.readFileSync("site/season-" + n + ".json", "utf8")).chapters[0].step1, "compete keeps one step");
});

// --- The first query and chapter I's Where to look ------------------------------------------------------------------

test("landing: the About's first-query block is FIRST_QUERY, coloured as the terminal colours it", async () => {
  const app = await import("./site/app.js"), term = await import("./site/terminal.js");
  const block = fs.readFileSync("site/index.html", "utf8").match(/<pre class="landing-sql">([\s\S]*?)<\/pre>/)[1];
  assert.equal(block, term.highlightSql(app.FIRST_QUERY + ";").trimEnd());
});

test("chapter I: its two steps count their Where to look apart (hint_where carries the step)", async () => {
  const { freshState } = await import("./site/state.js");
  const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8"));
  const ch1 = data.chapters.find(c => c.n === 1), ch2 = data.chapters.find(c => c.n === 2), s = freshState();
  assert.deepEqual(whereOpened(s, ch1, 1), [1, { chapter: 1, mode: "learn", step: 1 }]);
  assert.deepEqual(whereOpened({ ...s, step1: "18 May 1912" }, ch1, 1), ["1b", { chapter: 1, mode: "learn", step: 2 }]);
  assert.deepEqual(whereOpened(s, ch2, 2), [2, { chapter: 2, mode: "learn" }], "other chapters unchanged");
  assert.match(fs.readFileSync("site/app.js", "utf8"), /const \[key, params\] = whereOpened\(state, data\.chapters\.find\(c => c\.n === n\), n\);\n\s+if \(state\.hintsWhere\.includes\(key\)\) return;/);
});

// --- Accounts (owner, 2026-11-14): Sign in with Google, shipped dark until GOOGLE_CLIENT_ID and ACCOUNTS_URL are set.
test("accounts: Sign out pushes this browser's saves, then removes them, and removes nothing when the push fails (R1-11)", async () => {
  const acc = await import("./site/account.js");
  const mk = () => { const m = { "ritz.learn": '{"solved":[1]}', "ritz.exercises": "[]", "ritz.theme": "night", "ritz.consent": "yes" };
    return { m, getItem: k => m[k] ?? null, removeItem: k => { delete m[k]; } }; };
  const s = mk(), sent = [];
  await acc.signOutSaves("tok", s, async b => { sent.push(JSON.parse(b)); });
  assert.deepEqual(sent[0].saves, { "ritz.learn": '{"solved":[1]}', "ritz.exercises": "[]" });
  assert.equal(sent[0].token, "tok");
  assert.deepEqual(Object.keys(s.m).sort(), ["ritz.consent", "ritz.theme"], "only the synced keys go");
  const f = mk();
  await assert.rejects(acc.signOutSaves("tok", f, async () => { throw new Error("offline"); }));
  assert.equal(Object.keys(f.m).length, 4, "a failed push keeps everything");
});
test("accounts: off while GOOGLE_CLIENT_ID is empty, no sign-in UI and no Google script anywhere", async () => {
  const acc = await import("./site/account.js");
  assert.equal(acc.ACCOUNTS_ON, acc.GOOGLE_CLIENT_ID !== "" && acc.ACCOUNTS_URL !== "", "the client id and the URL are the whole switch");
  // the same module with both constants emptied (a copy beside it, so its imports resolve): it touches no page at all
  const src0 = fs.readFileSync("site/account.js", "utf8").replace(/(export const (GOOGLE_CLIENT_ID|ACCOUNTS_URL) = )"[^"]*"/g, '$1""');
  const tmp = "site/.account-dark-" + process.pid + ".mjs";
  fs.writeFileSync(tmp, src0);
  try {
    const dark = await import("./" + tmp);
    assert.equal(dark.ACCOUNTS_ON, false);
    const trap = new Proxy({}, { get() { throw new Error("touched the page while accounts are off"); } });
    const saved = globalThis.document; globalThis.document = trap;
    try { assert.equal(dark.wireAccount(() => {}), false); assert.equal(await dark.startSync(), false); assert.equal(dark.signedIn(), false); }
    finally { globalThis.document = saved; }
  } finally { fs.unlinkSync(tmp); }
  // the corner square is added by account.js at run time: the pages' static .corners stay identical (test_handbook)
  assert.equal(acc.accountButton(false).title, "Sign in to save your progress across devices");
  assert.match(acc.accountButton(false).html, /stroke="currentColor"[\s\S]*<span class="btn-text">Sign in<\/span>$/);
  assert.match(acc.accountButton(true).html, /class="btn-text">Saved<\/span>$/);
  assert.match(src0, /corners\.append\(corner\)/, "last in the corners box: right to left Sign in, Day/Night, Feedback");
  assert.match(fs.readFileSync("site/learn/handbook.js", "utf8"), /wireAccount\(/, "the handbook pages carry it too");
  const files = execFileSync("git", ["ls-files", "site"], { encoding: "utf8" }).split("\n").filter(f => /\.(html|js)$/.test(f) && !["site/account.js", "site/privacy.html"].includes(f) && !f.startsWith("site/i18n/"));   // the notice describes it; the translation tables carry account.js's strings
  for (const f of files) assert.ok(!/accounts\.google\.com\/gsi|Sign in with Google/.test(fs.readFileSync(f, "utf8")), f + ": the sign-in lives in account.js only");
  const src = fs.readFileSync("site/account.js", "utf8");
  assert.equal(src.match(/loadGis\(\)/g).length, 2, "Google's script is loaded in one place: the sign-in button's press");
  assert.match(fs.readFileSync("site/app.js", "utf8"), /if \(!seasonId\) wireAccount\(/, "never in compete");
});

test("accounts: the stored session, the synced keys, the size cap", async () => {
  const acc = await import("./site/account.js");
  assert.deepEqual(acc.readAccount(JSON.stringify({ token: "k.1.s", expires: 2000 }), 1000), { token: "k.1.s", expires: 2000 });
  assert.equal(acc.readAccount(JSON.stringify({ token: "k.1.s", expires: 900 }), 1000), null, "expired");
  for (const bad of [null, "", "nope", "{}", '{"token":""}', '{"token":3,"expires":9e15}']) assert.equal(acc.readAccount(bad, 1000), null);
  const store = { "ritz.learn": "{}", "ritz.compete": "{}", "ritz.consent": "yes", "ritz.admin.board": "x", "ritz.exercises": "[]", "ritz.account": "{}" };
  assert.deepEqual(Object.keys(acc.localSaves(k => store[k] ?? null)), ["ritz.learn", "ritz.exercises"], "learn and the exercises only, never compete, consent or the desk");
  const ok = acc.pushBody("t", store, 5, ["ritz.learn"]);
  assert.deepEqual(JSON.parse(ok.body), { action: "push", token: "t", saves: { "ritz.learn": "{}", "ritz.exercises": "[]" }, clientAt: 5, replace: ["ritz.learn"] });
  assert.equal(acc.pushBody("t", { "ritz.learn": JSON.stringify({ notes: "x".repeat(acc.SAVES_MAX) }) }, 5).error, "saves too large");
  // a full learn save (twelve chapters, their walkthroughs and winning queries, 20 history queries, 2,000 characters of
  // notes) measured 32,345 characters on 2026-11-14: well under the cap
  const s = freshState();
  for (let n = 1; n <= 12; n++) { s.solved.push(n); s.cracked[n] = "SELECT ".repeat(50); s.howto[n] = { steps: ["step ".repeat(60)], sql: [["note ".repeat(20), "SELECT ".repeat(150)]] }; }
  s.history = Array(20).fill("SELECT ".repeat(40)); s.notes = "x".repeat(2000);
  assert.ok(JSON.stringify(acc.localSaves(k => k === "ritz.learn" ? JSON.stringify(s) : null)).length < acc.SAVES_MAX / 2);
});

test("accounts: a pull merges by the bridge's rule, the save further along wins, lists are a union", async () => {
  const acc = await import("./site/account.js");
  const learn = (solved, totalQueries) => JSON.stringify({ ...freshState(), solved, totalQueries });
  const here = { "ritz.learn": learn([1, 2], 30), "ritz.exercises": '["a","b"]' };
  const w = acc.pullWrites({ "ritz.learn": learn([1, 2, 3], 10), "ritz.exercises": '["b","c"]', "ritz.compete": "{}", "ritz.consent": "no" }, k => here[k] ?? null);
  assert.deepEqual(Object.keys(w).sort(), ["ritz.exercises", "ritz.learn"], "never compete or consent");
  assert.equal(JSON.parse(w["ritz.learn"]).solved.length, 3);
  assert.deepEqual(JSON.parse(w["ritz.exercises"]), ["a", "b", "c"]);
  assert.deepEqual(acc.pullWrites({ "ritz.learn": learn([1], 99) }, k => here[k] ?? null), {}, "a save behind this browser's is never written: no wipe");
  assert.deepEqual(acc.pullWrites({}, k => here[k] ?? null), {});
  assert.deepEqual(acc.pullWrites({ "ritz.learn": learn([], 0) }, () => null), { "ritz.learn": learn([], 0) }, "a fresh browser takes the server's");
  assert.equal(acc.savesText({ "ritz.exercises": "[]", "ritz.learn": "{}" }), acc.savesText({ "ritz.learn": "{}", "ritz.exercises": "[]" }), "key order never makes a push");
});

test("accounts: the email form's checks, and the password verifier derived in the browser (never the password)", async () => {
  const acc = await import("./site/account.js");
  const crypto = await import("node:crypto");
  assert.equal(acc.normEmail("  Ann@Example.ORG "), "ann@example.org");
  assert.equal(acc.emailError(""), "Type your email address.");
  for (const bad of ["ann", "ann@", "a b@c.de", "a@b", "<a@b.cd>", "x".repeat(120) + "@a.bc"]) assert.ok(acc.emailError(bad), bad);
  assert.equal(acc.emailError(" Ann@Example.org "), "");
  assert.ok(acc.passwordError("1234567")); assert.equal(acc.passwordError("12345678"), "");
  const v = await acc.passwordVerifier(" Ann@Example.org ", "correct horse");
  assert.equal(v, await acc.passwordVerifier("ann@example.org", "correct horse"), "deterministic, the address in any case");
  assert.equal(v, crypto.pbkdf2Sync("correct horse", "ritz-affair|ann@example.org", acc.VERIFIER_ITERATIONS, 32, "sha256").toString("base64url"), "PBKDF2-SHA256, salted by the address");
  assert.match(v, /^[A-Za-z0-9_-]{43}$/, "the shape accounts_script.gs accepts");
  assert.notEqual(v, await acc.passwordVerifier("bob@example.org", "correct horse"), "a different address, a different verifier");
  assert.ok(!v.includes("horse"));
  assert.ok(acc.VERIFIER_ITERATIONS >= 200000);
  for (const e of ["wrong email or password", "wrong code", "code expired", "busy", "try later"]) assert.ok(acc.EMAIL_ERRORS[e], e + " has its plain words");
  const src = fs.readFileSync("site/account.js", "utf8");
  for (const ac of ["email", "current-password", "new-password", "one-time-code"]) assert.ok(src.includes('autocomplete="' + ac + '"'), ac);
  assert.ok(!/action: "(signin|register|reset)", email: normEmail\(email\), (password|pw)\b/.test(src), "only the verifier is sent");
});

test("accounts: the news opt-in is unticked, separate from signing in, and kept with the session", async () => {
  const acc = await import("./site/account.js");
  const a = acc.sessionOf({ token: "t", expires: 9, email: "a@b.cd", emailSig: "s", updates: true, saves: {} });
  assert.deepEqual(a, { token: "t", expires: 9, email: "a@b.cd", emailSig: "s", updates: true }, "nothing else from the answer");
  assert.deepEqual(acc.sessionOf({ token: "u", expires: 10 }, a), { ...a, token: "u", expires: 10 }, "a pull renews the token and keeps the address");
  assert.deepEqual(acc.sessionOf({ token: "u", expires: 10, updates: false }, a).updates, false);
  assert.deepEqual(acc.sessionOf({ token: "u", expires: 10, email: 3, updates: "yes" }), { token: "u", expires: 10 }, "wrong types dropped");
  assert.equal(acc.UPDATES_LABEL, "Email me about new games and updates (about once a month at most; unsubscribe anytime)");
  const src = fs.readFileSync("site/account.js", "utf8");
  assert.equal((src.match(/type="checkbox"/g) || []).length, 2, "on the registration form and in Manage");
  assert.ok(!/type="checkbox"[^>]*checked/.test(src), "never ticked by default");
  assert.match(src, /updates: \$\("#acct-news"\)\.checked/, "registration sends the box as it is");
});

// --- i18n (plan 2026-12-04-french-spanish, P1): t() at display, English unchanged ---------------------------------
const i18n = await import("./site/i18n.js");
const SITE_JS = () => [...fs.readdirSync("site").filter(f => f.endsWith(".js")).map(f => "site/" + f),
  ...fs.readdirSync("site/learn").filter(f => f.endsWith(".js")).map(f => "site/learn/" + f)];
// The string literals of a call's first argument (its key, or a ternary of keys), for every t( and strict.js's tr(.
function literalKeys(src) {
  const keys = new Set();
  for (const m of src.matchAll(/(?<![\w.$])tr?\(/g)) {
    let i = m.index + m[0].length, depth = 0;
    for (; i < src.length; i++) {
      const c = src[i];
      if (c === '"' || c === "'") {
        let j = i + 1, s = "";
        for (; src[j] !== c; j++) s += src[j] === "\\" ? src[j] + src[++j] : src[j];
        if (depth === 0) keys.add(eval(c + s + c));   // the literal's value, escapes and all
        i = j;
      } else if (c === "(" || c === "[" || c === "{") depth++;
      else if (c === ")" || c === "]" || c === "}") { if (depth-- === 0) break; }
      else if (c === "," && depth === 0) break;
    }
  }
  return keys;
}
// Every key a translation table needs: the literals inside t(), plus the English constants translated where shown.
async function i18nKeys() {
  const keys = new Set();
  for (const f of SITE_JS()) for (const k of literalKeys(fs.readFileSync(f, "utf8"))) keys.add(k);
  const add = (...a) => a.flat(Infinity).forEach(k => typeof k === "string" && keys.add(k));
  const strict = await import("./site/strict.js"), acc = await import("./site/account.js"), ex = await import("./site/learn/exercises.js");
  const app = await import("./site/app.js");
  add(BADGES.map(([n, x]) => [n, x]), [...Array(200).keys()].map(rank), onb.CALLOUTS.map(c => c[1]), onb.PROLOGUE_STEPS,
    [false, true].map(n => onb.tourSteps(n, true).map(s => s.slice(1))), ex.EX_CALLOUTS.map(c => c[1]), app.TAUNTS, app.EVE_REPLY, Object.values(app.SHAPE_REPLY),
    Object.values(strict.SQLITE_FUNCS), Object.values(strict.STRICT_SECTIONS).map(s => s[1]), acc.UPDATES_LABEL, Object.values(acc.EMAIL_ERRORS),
    "ledgers", "tables", JSON.parse(fs.readFileSync("site/chapters.json", "utf8")).cast.map(c => c.nationality));
  // the handbook's builder: its t() literals (menu row, pagers, switcher) and the table of contents' labels and blurbs
  for (const k of literalKeys(fs.readFileSync("colour_learn.mjs", "utf8"))) keys.add(k);
  add((await import("./colour_learn.mjs")).CHAPTERS.map(c => c.slice(1)));
  for (const [f, names] of [["site/app.js", ["NAMES_ASK"]], ["site/account.js", ["ACCOUNT_MSG", "DELETE_ASK", "SIGNIN_MSG"]], ["site/strict.js", ["DATE_TEXT"]]])
    for (const n of names) add(fs.readFileSync(f, "utf8").match(new RegExp("const " + n + ' = "([^"]*)"'))[1]);
  return keys;
}

test("i18n: English needs no table; an unknown language falls back to English; {vars} fill in", async () => {
  assert.equal(await i18n.useLang("en"), "en");
  assert.equal(await i18n.useLang("tlh"), "en", "no loader: English");
  assert.equal(await i18n.useLang(""), "en");
  assert.equal(i18n.t("Chapter {n} of {total}", { n: "I", total: "VIII" }), "Chapter I of VIII");
  assert.equal(i18n.t("{a} and {missing}", { a: 1 }), "1 and {missing}", "an unknown var stays visible");
  i18n.setStrings("fr", { "Day edition": "Edition du jour {x}" });
  assert.equal(i18n.lang(), "fr");
  assert.equal(i18n.t("Day edition", { x: 1 }), "Edition du jour 1");
  assert.equal(i18n.t("Night edition"), "Night edition", "a missing key reads English");
  assert.match(strictHtml({ error: "x", why: "y", anchor: "types" }), /href="https:\/\/alephb\.uk\/learn\/fr\/select-where\.html#types"/, "the French game links the French handbook");
  i18n.setStrings("en", {});
  assert.match(strictHtml({ error: "x", why: "y", anchor: "types" }), /href="https:\/\/alephb\.uk\/learn\/select-where\.html#types"/);
});

test("i18n: the English game page opens in the language last picked, never for a season, debug or compete game", async () => {
  const { langRedirect } = await import("./site/state.js");
  assert.equal(langRedirect("fr", "", ""), "fr/");
  assert.equal(langRedirect("es", "?x=1", "#h"), "es/?x=1#h");
  for (const s of [null, "en", "de", ""]) assert.equal(langRedirect(s, ""), "", String(s));   // no storage (a crawler), English, unknown
  for (const q of ["?season=a&board=b", "?chapter=3", "?admin"]) assert.equal(langRedirect("fr", q), "", q);
  assert.equal(langRedirect("fr", "", "", true), "", "a compete game under way");
});

test("French typography: no-break spaces before : ; ? ! and inside guillemets, at display only (R7-24)", () => {
  assert.equal(i18n.frenchSpaces("Quelle lettre ? « Dehors. » Attendu : 6 ; oui !"),
    "Quelle lettre\u202f? «\u00a0Dehors.\u00a0» Attendu\u00a0: 6\u202f; oui\u202f!");
  assert.equal(i18n.frenchSpaces("a: b"), "a: b", "nothing without a space before");
  for (const f of ["plot_fr.py", "db_fr.py", "site/i18n/fr.js", "site/fr/chapters.json"])
    assert.doesNotMatch(fs.readFileSync(f, "utf8"), /[\u00a0\u202f]/, f + ": the sources stay plain");
  for (const f of ["site/app.js", "site/learn/handbook.js"]) assert.match(fs.readFileSync(f, "utf8"), /typeset\(document\.body\)/, f + " typesets the French page");
});

test("i18n: a season link on a French or Spanish page goes to the English game; walkthroughs are kept per language", async () => {
  const { seasonRedirect, howtoIn } = await import("./site/state.js");
  assert.equal(seasonRedirect("fr", "?season=abc&board=x", "#h"), "../?season=abc&board=x#h");
  assert.equal(seasonRedirect("es", "?season=abc", ""), "../?season=abc");
  assert.equal(seasonRedirect("en", "?season=abc", ""), "", "English stays");
  assert.equal(seasonRedirect("fr", "?chapter=3", ""), "", "only a season link leaves");
  const old = migrateSave({ solved: [1], howto: { 1: { steps: ["a"], sql: [] }, 2: null } });
  assert.deepEqual(old.howto, { 1: { en: { steps: ["a"], sql: [] } }, 2: null }, "an older save's walkthrough is English's");
  assert.deepEqual(howtoIn(old, 1, "en"), { steps: ["a"], sql: [] });
  assert.equal(howtoIn(old, 1, "fr"), null, "French opens it again from the answer");
  assert.equal(howtoIn(old, 3, "en"), null);
  assert.deepEqual(migrateSave(old).howto, old.howto, "migrating twice changes nothing");
});

test("i18n: pseudo-language xx, every visible string of the game and handbook builders goes through t()", async () => {
  const term = await import("./site/terminal.js"), fb = await import("./site/feedback.js"), acc = await import("./site/account.js");
  const tasks = await import("./site/learn/tasks.js"), endings = await import("./site/endings.js"), board = await import("./site/board.js");
  i18n.setStrings("xx", new Proxy({}, { get: (o, k) => typeof k === "string" ? "[" + k + "]" : undefined }));
  try {
    // Data the builders show as is (chapters.json, the player's words, SQL, numerals, the paper's name) is given
    // bracketed or removed; what is left with a letter in it was written in a module without t().
    const left = html => {
      let s = html.replace(/<pre[\s\S]*?<\/pre>/g, " ").replace(/<div class="pg-error">[\s\S]*?<\/div>/g, " ")
        .replace(/<code>[\s\S]*?<\/code>/g, " ").replace(/<[^>]*>/g, " ").replace(/&[a-z]+;|&#x?[0-9a-f]+;/gi, " ")
        .replace(/LE PETIT JOURNAL|PARIS|\?\?\?/g, " ");
      for (let prev; prev !== s;) { prev = s; s = s.replace(/\[[^[\]]*\]/g, " "); }
      return s.replace(/\b[IVX]+\b/g, " ").replace(/[^A-Za-z]/g, "");
    };
    const shown = [];
    const ch = { n: 2, objective: "[objective]", answer_form: "[form]", construct: "[construct]", tables: ["guest"], where: "[where `guest`]", board: "[board]" };
    const st = { ...freshState(), solved: [2], answers: { 2: "[answer]" }, badges: ["Needle"], cracked: { 2: "SELECT 1" }, part2: true, names: "[names]", notes: "[notes]" };
    shown.push(board.mastheadChapterHtml(2, 8, false), board.mastheadChapterHtml(2, 12, true), board.crackedHtml("SELECT 1"),
      board.currentObjectiveHtml(ch, st), board.boardCardsHtml(st, [ch]), howtoHtml({ steps: ["[step]"], sql: [["[note]", "SELECT 1"], ["[last]", "SELECT 2"]] }),
      themeButtonHtml("day"), themeButtonHtml("night"), erdButtonHtml(true).label, erdButtonHtml(false).label,
      term.renderResults(null), term.renderResults({ columns: ["c"], values: Array.from({ length: ROW_CAP + 1 }, () => ["v"]) }).replace(/<table>[\s\S]*<\/table>/, ""),
      term.emptyRun(), term.runInfo({ error: "e" }), term.runInfo({ res: { values: [1] } }),
      endings.shareHtml(endings.shareText("[rank]", 5)), endings.certificateHtml(st), endings.part2Ending({ endings: { part2: "[ending]" } }),
      fb.dialogHtml(), ...["", "m".repeat(3000)].map(m => fb.feedbackPayload(m, "", "/").error), fb.feedbackPayload("m", "bad", "/").error,
      acc.accountButton(true).html, acc.accountButton(true).title, acc.accountButton(false).html, acc.accountButton(false).title, acc.signinButtonHtml(),
      acc.emailError(""), acc.emailError("bad"), acc.passwordError("pw"), tasks.notYet(1, 2), tasks.notYet(2, 2), resetMessage("learn"));
    const schema = { t: [["id", "INTEGER", 1], ["x", "TEXT", 0], ["y", "INTEGER", 0]] };
    for (const q of ["SELECT x, COUNT(*) FROM t", "SELECT x FROM t WHERE y = '3'", "SELECT ifnull(x, 1) FROM t", "SELECT x FROM t LIMIT 1, 2",
      "SELECT x AS 'a b' FROM t", "SELECT `x` FROM t", "SELECT x FROM t WHERE x == 1", "SELECT x FROM t WHERE y", "SELECT x FROM t WHERE y + x > 1",
      "SELECT DISTINCT x FROM t ORDER BY y", "SELECT x FROM t WHERE x GLOB 'a'", "SELECT max(y, 1) FROM t", "SELECT SUM(x) FROM t", "SELECT x FROM t UNION SELECT y FROM t"]) {
      const r = strictCheck(q, schema);
      assert.ok(r, q + " is refused");
      shown.push(term.strictHtml(r).replace(/<p class="why">[\s\S]*?<\/p>/, m => m.replace(/\b(?:t|x|y|a|b|ifnull|max|SUM|COUNT|GLOB|LIMIT|AS|UNION)\b/g, " ")));
    }
    const tables = { guest: ["id", "name"] };
    for (const [m, s] of [["near \"Ritz\": syntax error", "SELECT * FROM guest WHERE name = Hotel Ritz"], ["near \"FROM\": syntax error", "SELECT a, FROM guest"],
      ["near \"y\": syntax error", "SELECT x y y FROM guest"], ["incomplete input", "SELECT (x FROM guest"], ["unrecognized token: \"'a\"", "SELECT 'a FROM guest"],
      ["no such table: guests", "SELECT * FROM guests"], ["no such table: zzz", "SELECT * FROM zzz"], ["no such column: x", "SELECT x FROM guest"],
      ["no such column: x", "SELECT x"], ["x", "SELECT \u2018a\u2019 FROM guest"]])
      shown.push(term.errorHtml(m, term.sqliteHelp(m, s, tables)));
    shown.push(term.dateArithmeticNote("SELECT * FROM t WHERE y = 1912-05-18", schema), term.runSql(null, "SELECT * FROM t, t", schema, {}).error);
    for (const h of shown) assert.equal(left(String(h)), "", "outside t(): " + h);
  } finally { i18n.setStrings("en", {}); }
});

test("i18n: every translation table under site/i18n/ covers every key, with the same {vars} and tags, and no stale key", async () => {
  const keys = await i18nKeys();
  assert.ok(keys.size > 250, "the key collector finds the strings (" + keys.size + ")");
  for (const k of ["Day edition", "Needle", "Ganimard himself", "Grammar: {section}", "Types", "{f}() is not standard SQL: use {fix} instead.",
    "Reviewing chapter <b>{n}</b> of {total}", "Show solution", "Try it here", "Sign in with Google", "The archives are open.", "nothing like it"])
    assert.ok(keys.has(k), k);
  const vars = s => [...s.matchAll(/\{(\w+)\}/g)].map(m => m[1]).sort().join(",");
  const tags = s => [...s.matchAll(/<\/?([a-z]+)/g)].map(m => m[0]).sort().join(",");
  const dir = "site/i18n";
  for (const f of fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => f.endsWith(".js")) : []) {
    const table = (await import("./" + dir + "/" + f)).default;
    for (const k of keys) {
      assert.ok(typeof table[k] === "string" && table[k], f + " lacks " + JSON.stringify(k));
      assert.equal(vars(table[k]), vars(k), f + ": the {vars} of " + k);
      assert.equal(tags(table[k]), tags(k), f + ": the tags of " + k);
    }
    for (const k of Object.keys(table)) assert.ok(keys.has(k), f + ": stale key " + JSON.stringify(k));
    const code = f.replace(".js", "");
    assert.ok(fs.readFileSync("site/i18n.js", "utf8").includes(code + ': () => import("./i18n/' + f + '")'), f + " has its literal loader");
  }
});

test("i18n: t() is called only at display, never while a module loads (modules stay side-effect free)", () => {
  for (const f of SITE_JS()) {
    for (const line of fs.readFileSync(f, "utf8").split("\n"))
      if (/^(export )?const [A-Z_]+ = /.test(line)) assert.ok(!/(?<![\w.$])tr?\(/.test(line.replace(/\/\/.*$/, "")), f + ": " + line.slice(0, 80));
  }
});

test("accented words: the strict checker, Ctrl+F, the colouring and the quote hint read them as words (R3-1..3)", () => {
  const S = { hotel_register: [["id", "INTEGER", 1], ["guest_name", "TEXT", 0], ["price", "INTEGER", 0]] };
  const check = q => strictCheck(q, S, true);   // debug: a parse failure throws instead of letting the query through
  assert.equal(check("SELECT guest_name, COUNT(*) AS séjours FROM hotel_register").anchor, "group-by");
  assert.equal(check("SELECT guest_name AS huésped FROM hotel_register WHERE price = '150'").anchor, "types");
  assert.equal(check("SELECT price * 2 AS período FROM hotel_register WHERE período > 3").anchor, "aliases");
  assert.equal(check("SELECT guest_name AS año FROM hotel_register"), null);
  assert.equal(formatSql("select count(*) as días from policías"), "SELECT COUNT(*) AS días\nFROM policías");
  assert.equal(highlightSql("as días"), '<span class="sql-kw">as</span> <span class="sql-id">días</span>\n');
  assert.match(sqliteHelp('near "Ritz": syntax error', "SELECT * FROM r WHERE place = Hôtel Ritz", { r: ["place"] }).why, /'Hôtel Ritz'/);
  assert.match(sqliteHelp('near "Vendôme": syntax error', "SELECT * FROM r WHERE pickup = Place Vendôme", { r: ["pickup"] }).why, /'Place Vendôme'/);
});
