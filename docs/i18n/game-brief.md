# Brief for P3: the game's learn mode in French and Spanish (2026-12-05)

Read first: `CLAUDE.md` (the French/Spanish paragraph, Plot and data, Shortcut check), `docs/i18n/terms.md` (approved
names and terms: use them exactly), `docs/superpowers/plans/2026-12-04-french-spanish.md` (sections 2-3 and P3),
`site/i18n/<lang>.js` (interface labels the page must match). Load the humanizer skill and apply it to every sentence.

P3 ships the game hidden: `site/<lang>/index.html` (noindex, not in a sitemap, no switcher) over the English database.
Database text (`db_<lang>.py`) is P4: SQL literals, table values and discovery needles stay English for now.

## Plot overlay (`plot_<lang>.py`)
- UTF-8 NFC, real accents. Keys from `plot.OVERLAY_KEYS`; `plot.overlay_missing` lists what must be present: `TEXT[n]`
  title/story/objective/answer_form/telegram for chapters 1-12, `WHERE`, `HOWTO`, `BOARD`, `EXPLAIN` where the English
  has one, `STEP1` objective/answer_form/board/where, `CAST[name]` (bio, notes as `[[chapter, text], ...]`; keep the
  English name as the key, translated display names only if terms.md says so), `ENDINGS`, `WRONG_SUSPECTS` (keys stay the
  English normalised names), `WRONG_DEFAULT`.
- Compete stays English: never translate `*_compete` fields.
- Leave out `DISCOVERY`, `SQL_LABELS` and `LIKE` in P3 (they follow the database in P4).
- Keep every `{placeholder}`, `**bold**` and `*italic*` run (same count of runs; stories: person at first mention, at most
  one phrase saying what to find), `\n\n` paragraphs and `| cell |` tables. Never emphasise a clue value.
- Telegrams: upper case, ASCII, STOP between sentences, as in English.
- Story register: usted/vous in dialogue as terms.md says; interface: tu (es), vous (fr).
- Values students type or search for (dates, times, plates, amounts, suites, places, names in the data) are written
  exactly as the English data holds them in P3, so a filter copied from the story still works. Never quote an earlier
  chapter's answer; never add a word that hands a clue back (Shortcut check).
- `HOWTO` steps describe the SQL in prose; the SQL itself comes from plot.py.

## Game page (`site/<lang>/index.html`)
- Copied from `site/index.html`: same ids, classes, data-*, scripts and styles one level deeper (`../`), `<html lang>`,
  `<meta name="robots" content="noindex">`, no canonical/og:url/hreflang yet, no switcher. Prose, aria-labels, titles and
  the landing's `<details class="landing-about">` translated; handbook links go to `../learn/<lang>/...`; privacy and desk
  links stay English (P5). Chapter titles from terms.md.

## Checks and report
`python3 generate_db.py` (fails on a missing overlay key, a broken plot or a story rule), `python3 -m unittest`,
`node --test test_site.mjs test_handbook.mjs`. Fix failures on your own files; list any that need code elsewhere.
Report at most one screen: branch, files, test counts, anything unsure. Never paste raw output or file text. Stop any
background shell before reporting. Commit messages end with "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"
(Opus agents: "Claude Opus 5.5"). Never push or merge.
