# Whole-site review: logic, design, natural wording (2026-12-06)

Owner's request: "Launch a big thorough review of website on logic, design, wording being natural (humanizer)
using Fable. Plan thoroughly before doing the actual checking."

Report only: no reviewer edits the repo. Fixes come after, in batches the owner picks from the ranked list.

## Surfaces

| Surface | Files | Languages |
|---|---|---|
| Game, learn mode (landing, prologue, tour, chapters I-XII, case board, suspects, badges, extra editions, films, share, certificate) | `site/index.html`, `app.js`, `state.js`, `board.js`, `onboarding.js`, `badges.js`, `suspects.js`, `endings.js`, `howto.js`, `terminal.js`, `strict.js`, `ui.js`, `stats.js`, `shared.js`, `account.js`, `feedback.js`, `style.css`; `plot.py`, `generate_db.py`, `site/chapters.json`, `site/mystery.sqlite` | EN, FR (`site/fr/`, `plot_fr.py`, `db_fr.py`, `site/i18n/fr.js`), ES (same, `_es`) |
| Game, compete mode (seasons 1-5, join, clock, close pop-up) | same modules, `site/season-<n>.{json,sqlite}` (gitignored, built), `apps_script.gs` | EN only |
| Handbook (19 pages, exercises workbench, lesson tasks) | `site/learn/*.html`, `learn/*.js`, `learn/learn.css`, `bakery.py`, `colour_learn.mjs` | EN, FR (`site/learn/fr/`), ES (`site/learn/es/`) |
| Privacy notice | `site/privacy.html`, `site/fr/privacy.html`, `site/es/privacy.html` | EN, FR, ES (FR/ES fact-checked 2026-12-06: no need to redo) |
| Clerk's Desk (teachers) and board | `admin.html`, `monitor*.html`, `explore.html`, `inbox.html`, `leaderboard.html` + their modules, `admin.css` | EN |
| Closing films | `site/video/`, `site/fr/video/`, `site/es/video/`, `docs/mockups/films_*.json` | EN, FR, ES |

## Reviewers (eight, Fable, run in parallel)

| Id | Dimension | Scope |
|---|---|---|
| R1 | Logic: the game's code | game modules above, learn and compete flows, saves, sync, import, events |
| R2 | Logic: the English puzzles and story | chapters I-XII and compete seasons 1-5 against their data |
| R3 | Logic: French and Spanish parity | the FR/ES game against the EN game, FR/ES handbook runtime |
| R4 | Logic: the handbook's teaching content | the EN handbook (FR/ES spot checks), exercises and tasks |
| R5 | Design and UX | every surface in a browser, desktop and phone width, day and night |
| R6 | Wording, English (humanizer) | every English text a reader sees |
| R7 | Wording, French (humanizer, in French) | every French text |
| R8 | Wording, Spanish (humanizer, in Spanish) | every Spanish text |

Overlaps are deliberate only where noted: R1 reads code behaviour, R5 what a person sees; R2 owns English story logic,
R6 its phrasing; R4 owns whether the handbook is right, R6 how it reads.

## Rules for every reviewer

1. Read-only. Never edit, stage, commit or push anything in the repo, never run `generate_db.py` (it rewrites tracked
   files), never touch `site/`. Scratch scripts go in your own scratch directory. The one place you write is your
   findings file: `docs/audits/2026-12-06-site-review/<Id>.md` (gitignored: it may name answers).
2. Read `CLAUDE.md` first, at least the sections your scope touches. It records the owner's deliberate decisions.
   Never report one of them as a defect (examples: no encrypted answer key, the schema never outlines a chapter's
   solution tables, the strict INTEGER-vs-quoted rule, Velmont/Ortega decoys, ch11's known answer, telegrams in
   upper-case ASCII, "ADVERTISEMENTS", ads paused, no back link on game or handbook, desk fonts). If you think a
   decision is wrong, put it in a separate "Questions for the owner" section, never among the findings.
3. Never send anything to a live backend: no POST to any Apps Script URL, no feedback form send, no sign-in, no
   season join. Reading the live site (GET) is fine. The local site is served by
   `python3 -m http.server 8765 -d site` (R5 only starts it).
4. Every finding is concrete and checked, in this shape:

   `### <Id>-<n> [bug | fix | polish] <short title>`
   - Where: `file:line` or URL plus the step to reach it.
   - What: what happens or what the text says (short quote, at most ~20 words).
   - Why it matters: the reader or player it hurts, a concrete scenario.
   - Fix: one or two lines (for wording: the proposed rewrite in full).
   - Checked by: how you confirmed it (ran X, read Y, saw it at Z).

   `bug` = wrong behaviour, wrong fact, broken link or a puzzle that misleads; `fix` = works but should change
   (confusing, inconsistent, unnatural enough that a reader stumbles); `polish` = small. No vague findings ("could be
   clearer") without the rewrite. Group findings by surface. Put the counts by severity at the top of the file.
5. Spoilers: the findings file may name answers. Your final message must not be needed for anything but a summary.
6. Final message: at most one screen: the findings file path, counts by severity, the five most important findings
   in one line each, anything you could not check. Never paste raw tool output, logs or file dumps.
7. Every background shell or wait loop you start has a deadline and ends with its process
   (`end=$((SECONDS+600)); until ... || ((SECONDS>end)); do sleep 10; done`); stop all of them before your final
   message. Never use the owner's Chrome (`mcp__claude-in-chrome__*`); never resize it.

## Briefs

### R1 Logic: the game's code
Read the game modules (table above) and trace real flows end to end; find behaviour bugs a test does not catch.
Walk at least: first visit (consent, landing, Investigate, prologue skip/done, tour); chapter I's two steps (date then
report, the 17th reply, wrong answers, hint and Where to look, HOW IT'S DONE decrypt); solve, Next chapter, reload
mid-chapter and mid-step, review of a solved chapter, the case board and cracked query; Part I extra edition, Part II
pop-up, Part II, chapter XII, extra edition 2, share, certificate; New investigation; badges (every predicate in
`badges.js` against `docs/badges.md`); suspects gallery and pop-up timing; old-save migration (`migrateSave`);
account sync merge (`importWrites`, `pullWrites`, server `merge_` agreement); bridge import; compete (join refusals,
created/open/closed, clock with a wrong browser clock, reload, close pop-up, finish); GA events (fired once where
promised, never with answers or queries, off in debug); XSS (every value written as HTML escaped). Use node to import
the side-effect-free modules and exercise edge cases. Also look at language-specific paths (FR/ES `t()`, `lang()`,
`state.howto` per language) only where code branches on language. Out of scope: wording, visuals.

### R2 Logic: the English puzzles and story
For each learn chapter I-XII (`plot.py`, `site/chapters.json`, `solution.sql`, `site/mystery.sqlite`) and each compete
season 1-5 (`site/season-<n>.*`, `story_compete`): is the chapter solvable from what the student knows at that point
(story, objective, earlier answers, telegram, suspect cards, Hint, Where to look) without guessing? Does every fact
the text asserts match the data (dates, times, suites, amounts, names, who did what)? Do the story, objective, Hint,
Where to look and HOW IT'S DONE agree with each other and with the solution? Does the clue chain hold across chapters
(chapter N's answer used as chapter N+1 needs it)? Are accepted answer forms enough (try the spellings a student would
type through `generate_db.normalise`)? Then the Shortcut check (CLAUDE.md, five tries) once more by hand with sqlite3,
especially for anything changed since 2026-12-04 (the ch1 decoy rewrite). Endings and Part II code. Do not re-report
what the build already asserts; report human-judgment gaps. Out of scope: phrasing (R6).

### R3 Logic: French and Spanish parity
The FR and ES games (`site/<lang>/index.html`, `chapters.json`, `mystery.sqlite`, `plot_<lang>.py`, `db_<lang>.py`,
`site/i18n/<lang>.js`, `docs/i18n/terms.md`) against the English: every value a story or objective tells the student
to look for exists in the translated data in exactly the form printed (accents, case, singular/plural); LIKE-friendly
words survive; answers typed with or without accents are accepted; nothing a French or Spanish story says contradicts
its own data; translated telegrams and CASE labels line up with the SQL; HOW IT'S DONE steps match the SQL shown.
Runtime: serve nothing yourself; instead import the modules in node with the language tables and render builders
(as `test_site.mjs` does with `xx`) to find English leaking into FR/ES screens (strings outside `t()`, keys missing
from a table, untranslated data such as nationality, badge text, endings, share text, certificate, prologue). The
FR/ES handbook: each page's examples and results equal the English page's (the parity test checks structure; check
meaning: a translated question still asks what its solution answers). Switchers and hreflang go to the matching page.
Out of scope: the quality of the French or Spanish prose (R7, R8).

### R4 Logic: the handbook's teaching content
The 19 English pages of `site/learn/`: is every SQL statement and explanation correct, for PostgreSQL and for the
SQLite the examples run on (claims about NULL, GROUP BY, window functions, date handling, LIKE/ILIKE, set operations,
CTEs)? Does each example's result table match what its query returns (run them with sqlite3 on the bakery database
from `database.html`'s script, applying the terminal's semantics: case-sensitive LIKE, ILIKE as case-insensitive)?
Is a concept ever used before the page that teaches it (reading order = `CHAPTERS` in `colour_learn.mjs`)? Do the
Grammar sections match what `strict.js` actually refuses (each `pre.wrong` and its refusal)? Exercises and lesson
tasks: is each question unambiguous, does its expected row count match, would a reasonable different answer be
refused by `sameResult` (data-need, data-ordered, data-tolerance), does any question ask for more or less than the
solution returns? Glossary definitions accurate and linked to the right section? PostgreSQL vs SQLite article
accurate? "In the game" lines respect the Shortcut rule. Spot-check three FR and three ES pages for meaning drift.
Out of scope: prose style (R6).

### R5 Design and UX
Owns the browser: the built-in browser (`mcp__Claude_Browser__*`) only. Start `python3 -m http.server 8765 -d site`
in the background (with a deadline) and stop it at the end. Desktop width first, then phone width with
`resize_window` preset mobile (reset to desktop when done), day and night (`data-mood`, the Day/Night button, and
`colorScheme` dark). Walk: landing (EN, FR, ES), prologue, chapter I tour and both steps (answers in `solution.sql`
and `site/<lang>/chapters.json` if needed; play only on localhost), a solved chapter and Next, a later chapter reached
by playing (use `solution.sql`), the case board, suspects pop-up and gallery, badges panel, schema enlarge, terminal
(completion list, errors, refusals, long results), the extra editions and films (reach them by playing; if it takes too
long, say so), handbook index, one lesson page with a Try it here task, exercises workbench, glossary, privacy, the
desk pages (only up to the passphrase gate) and leaderboard (no data). Look for: overlaps, clipping, misalignment,
inconsistent spacing or type, unreadable contrast (check night), focus visibility and keyboard reachability, tap
targets under 44 px on phone, broken or missing images, layout shift, things that look clickable and are not (and the
reverse), dialogs that cannot be closed, text spilling at 390 px, inconsistency between EN/FR/ES layouts (longer
French and Spanish labels). Save screenshots of each finding as files in `docs/audits/2026-12-06-site-review/r5/`
and name them in the finding. Out of scope: wording.

### R6 Wording, English (humanizer)
Load the `humanizer` skill and apply it as a reviewer: flag tells and propose rewrites; never edit. Texts: the game's
`plot.py` text (stories, objectives, Where to look, HOW IT'S DONE, endings, cast bios and notes, board labels; story
voice is a 1912 newspaper pastiche: keep it, judge naturalness within it; telegrams stay terse upper-case), UI strings
in `site/*.js` and `site/index.html` (landing, landing-about, dialogs, errors, `sqliteHelp`, refusals' why sentences,
tour callouts, badges' text), the 19 handbook pages' prose, `privacy.html` (legal: flag only what reads badly; never
propose a change of meaning), `README.md`, the desk pages lightly, `docs/badges.md` not needed. English data and text
must stay pure ASCII: a rewrite never adds a curly quote or dash. Also flag inconsistencies of terms (the same thing
named two ways). Each finding gives the full rewrite. Prioritise what most readers see (landing, chapter I, handbook
index and first lessons).

### R7 Wording, French (humanizer, in French)
Load the `humanizer` skill and apply its patterns in French (calques from English, "non pas X mais Y", ternary
rhythm, inflated words, needless em dashes, anglicisms, unnatural word order). Read `docs/i18n/terms.md` and
`docs/i18n/page-brief.md` first; the approved terms are not up for change (put doubts under Questions for the owner).
Texts: `plot_fr.py`, `site/i18n/fr.js`, `site/fr/index.html`, the 19 pages of `site/learn/fr/`, `site/fr/privacy.html`
(already reviewed today: only real problems), `docs/mockups/films_fr.json`, French data in `db_fr.py` where a player
reads it (interviews, reports). Story register vous, interface vous; check typography (French spacing before ; : ! ?
in pages as the existing pages do it; guillemets), agreement, gender, tense consistency, capitalisation, and that the
same English term is translated the same way everywhere. Each finding gives the full corrected French.

### R8 Wording, Spanish (humanizer, in Spanish)
Same as R7 in Spanish: `plot_es.py`, `site/i18n/es.js`, `site/es/index.html`, `site/learn/es/`, `site/es/privacy.html`,
`docs/mockups/films_es.json`, `db_es.py`'s readable data. Story register usted, interface tú (check no mixing), neutral
Spanish that reads naturally in Spain and Latin America, inverted marks ¿ ¡, accents, agreement, calques from English,
consistency of terms with `terms.md`. Each finding gives the full corrected Spanish.

## After the reviewers

1. Main reads the eight findings files, removes duplicates and anything CLAUDE.md records as decided, and checks
   every `bug` itself (or with one verifier agent if there are many), marking each confirmed or dropped.
2. A single ranked summary, `docs/audits/2026-12-06-site-review/SUMMARY.md`: confirmed bugs first, then fixes by
   surface, then polish, then questions for the owner; with proposed fix batches (one batch = one coherent change a
   session can make and test).
3. The owner picks batches. Fixing is a separate step (tests green, Shortcut check for any puzzle change, humanizer
   rules for wording, the FR/ES parity rules), never during a timed class session.
