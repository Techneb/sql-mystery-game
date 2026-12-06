# French and Spanish: The Ritz Affair and The Clerk's Handbook (plan, 2026-12-04)

Owner decisions of 2026-12-04, fixed: FR + ES beside unchanged English URLs (`/ritz-affair/fr/`, `/ritz-affair/es/`,
`/learn/fr/`, `/learn/es/`); handbook, game learn mode (interface, story, database text), privacy and films translated;
compete and the desk stay English; SQL stays English (keywords, functions, table and column names); real accents in
FR/ES files only, answers fold accents (both normalisers); hreflang, indexed now, a language switcher; films get FR/ES
subtitles with English voices; Fable translators, then the humanizer rules; the owner reviews French, a second Fable
agent reviews Spanish against English.

## 1. Where English text lives today

| Where | Mechanism | Size (English) |
|---|---|---|
| `plot.py` | `TEXT[n]` (title, story, objective, answer_form, telegram; `*_compete` stays English), `CHAPTERS[i]` (board, construct, discovery `note`/`must_contain`, `explain`, `step1`), `WHERE`, `HOWTO`, `CAST` bio/notes, `WRONG_SUSPECTS`, `WRONG_DEFAULT`, `ENDINGS`, `STOP_WORDS` | learn prose ~26 KB |
| `plot.py` SQL | ~40 quoted literals: categorical ('theft', 'pound', 'jeweller', 'gentleman', 'coffee'), LIKE words ('%sapphire%', '%balcony%', '%Blue Star%', '%BEFORE DAWN%', 'PAYMENT%'...), CASE labels, proper nouns | |
| `generate_db.py` noise | `REPORT_TEXT`, `INTERVIEW_TEXT`, `OCCUP`, `NATION`, `TYPES`, `ITEMS`, `WITNESSES`, `TEL_WORDS`, `GUEST_*`, view/currency/direction/txn/destination literals | ~85 report, ~67 interview, ~43 guest-card distinct cells, ~70 categorical |
| `generate_db.py` planted | inline strings in `plant_part1`/`plant_part2`; `date_forms` | 61 planted telegrams |
| Game modules | literals and templates in `app.js`, `strict.js`, `terminal.js`, `account.js`, `endings.js`, `badges.js`, `onboarding.js`, `feedback.js`, `board.js`, `ui.js`, `suspects.js`, `howto.js`, `stats.js`, `shared.js` | ~500 literals, ~30 KB visible |
| Handbook modules | `learn/handbook.js`, `exercises.js`, `tasks.js` | ~2 KB |
| Static HTML | `site/index.html`, `site/privacy.html`, 19 `site/learn/*.html` | prose ~150-200 KB |
| `colour_learn.mjs` | `CHAPTERS` labels and blurbs | 1 KB |
| `bakery.py` | value lists, counts sentence | |
| `docs/mockups/films_v2.py` | subtitles, cards, captions | |

## 2. Mechanism

**UI strings, gettext-style keyed by the English text.** `site/i18n.js` (side-effect free): `t(en, vars)` returns
`T[en] ?? en` with `{name}` substitution; `lang()`; `useLang(code)` awaits a literal loader map
(`{fr: () => import("./i18n/fr.js"), es: () => import("./i18n/es.js")}`, literal so versioning and publish relinking
reach them); `setStrings(code, table)` for node and `colour_learn.mjs`. English needs no table and stays byte-identical.
Concatenated sentences become `t("Chapter {n} of {total}", {n, total})`. Stored ids (badge names in saves, GA events,
`useFeature` names) stay English; `t()` only at display. Boot (`app.js`, `handbook.js`, `exercises.js`) awaits
`useLang(document.documentElement.lang)`.

**Static pages: hand-maintained translated copies**, `site/fr/index.html`, `site/es/index.html`,
`site/learn/{fr,es}/*.html`, `site/{fr,es}/privacy.html`, pinned to the English source by a parity test: same ids,
scripts and styles modulo `../`, h2 ids, task/exercise `data-*`, code-block count, SQL equal with comments stripped,
result tables byte-equal.

**Assets.** Data files are fetched relative to the page (`fr/chapters.json`, `fr/mystery.sqlite`). Shared assets
(portraits, icons, blue-star.jpg, schema.svg) through one `asset(p)` helper in `ui.js`. `schema.svg` stays single.
`chapters.json` carries `films_dir` (`video/` once `site/<lang>/video/` exists, else `../video/`). `?season=` on an
FR/ES page redirects to the English page (compete is English only).

**Saves shared across languages** (`ritz.learn` etc.): answers, ids and slugs are identical, so the switcher works
mid-game and accounts/bridge/import need no change. `state.howto[n]` keyed by language, re-opened from the stored
answer when missing. FR/ES Part II hash lists also accept the English code.

**Plot text: an overlay per language.** `plot_fr.py`, `plot_es.py` (UTF-8, outside the ASCII grep) with the English keys:
`TEXT`, `WHERE`, `HOWTO`, `CAST`, `WRONG_SUSPECTS`, `WRONG_DEFAULT`, `ENDINGS`, `STEP1`, `DISCOVERY` (translated
needles and notes), `BOARD`, `EXPLAIN`, `SQL_LABELS`. `plot.localised(lang, dbmap)` merges; structure, ids, answers,
`meet`/`cleared` and SQL shape come from `plot.py` alone.

**Database text: a pass after the build, learn seed 1912 only.** `build_db(1912)` unchanged, then
`translate_db(conn, lang)`: whole-cell maps `{english: translated}` from `db_fr.py`/`db_es.py` for description,
transcript, occupation, nationality, type, view, currency, item, direction, destination, guest_card fields;
`telegram.text` via an ordered phrase map then a vocabulary assertion. Names, places, plates, streets, offices, trains
and banks stay. A missing cell fails the build. Plot SQL literals rewritten in `localised()`: non-wildcard literals via
the column maps, LIKE patterns via the overlay's `LIKE` map.

**generate_db.** `python3 generate_db.py` builds en, fr, es (deploy unchanged): `site/<lang>/mystery.sqlite`,
`site/<lang>/chapters.json` (`ensure_ascii=False`, `film_lines`, `films_dir`), the bakery blocks of
`site/learn/<lang>/database.html`. `solution.sql` stays English. `self_check(conn, V, mode, lang)` runs everything per
language; English ASCII rule only. Copy the built English connection with `backup` before translating.

**Normaliser (both copies, fixture).** NFKD and drop combining marks, plus oe/ae ligatures. Stop words gain
le, la, les, el, los, las, du, del, sr, sra, srta, don, dona, condesa, chambre, habitacion, malle, baul, plaque,
matricula, compte, cuenta, rapport, informe, telegrama, numero. Fixture adds an accented non-cast case written with
`\u` escapes. `date_forms` becomes the union of three languages; the 17th stays refused in every spelling.

**Handbook generated blocks.** `colour_learn.mjs` loops over `learn/`, `learn/fr/`, `learn/es/`, labels through `t()`;
writes `<!-- alternates -->` (hreflang en/fr/es/x-default) and `<!-- languages -->` (switcher); `.refusal` in the
page's language; `learn/sitemap.xml` for all three.

**Bakery values stay English** (recommended): examples, results and solutions identical across languages, no re-paste,
`HandbookResults` on all three folders. FR/ES `database.html` say the data values stay English, like the SQL.

## 3. What breaks in the data translation

- **LIKE clues and traps.** FR/ES decoys carry the same key nouns as the planted rows; translators get the `LIKE` map
  first and keep exact words and case. New checks: every LIKE trap returns rows; a sweep of `LIKE '%w%'` for each
  5+ letter content word of the story, objective and previous telegram never gives the answer alone; noise holds no
  `LIKE`-map clue word.
- **Discovery needles** ("18th of May", "neighbouring suite", "English coins", "pound") become overlay needles.
- **date_forms / the 17th decoy**: three-language union; Duroc's FR/ES interview names both dates.
- **LIKE and accents**: SQLite folds ASCII case only. Clue words used by LIKE traps avoid an accented first letter;
  `=` categorical values avoid accents where a natural word exists ('vol', 'robo', 'livre', 'libra', 'bijoutier',
  'joyero'). Data NFC, no NBSP, no curly quotes (a test).
- **Telegrams** uppercase ASCII; ch7's three alike R. wires, no account number, night wires initialled; re-run ch7.
- **Part II code** per language from the 9001 wire's phrase map; hashes with/without STOP plus the English forms.
- **Word answers**: names, numbers, plate, A-7, suite, address unchanged. Fix `hashes()`/`answer_forms()` to take the
  surname rule from the English form (or an `is_name` flag), not the translated one.
- **Encrypted walkthroughs**: language in the `howto_box` salt (English byte-identical), else languages share a keystream.
- **FILM_LINES and eggs** per language in `db_*.py`, shipped as `film_lines`; `badges.js` uses `data.film_lines ?? FILM_LINES`.
- **Names** (GUESTS, census) untranslated.
- **Story rules per language**: no earlier answer quoted, no planted value outside its chapter, balanced marks,
  WHERE/HOWTO answer-free, CAST notes clue-free, suspects walk I-XII. Tests parametrised over `LANGS`.
- **Prologue** rows/query per language; `FIRST_QUERY` unchanged, noise-only test per language.
- **Shortcut check by hand per language after P4**; each shortcut becomes a decoy plus a trap.

## 4. Publish, versioning, sitemaps, SEO

- `publish.mjs`: one resolve-and-relativise rule (resolve each relative src/href/import against its `site/` path,
  map `learn/*` to `learn/*` and the rest to `ritz-affair/*`, `path.posix.relative`), any depth. `bridgeFiles` skips
  fr/ and es/.
- `version_site.mjs` unchanged; the module-graph test must reach `i18n/fr.js`, `i18n/es.js`.
- Sitemaps: `site/sitemap.xml` adds fr/, es/ landing and privacy by hand; the learn one generated.
- Per page: `<html lang>`, self canonical, hreflang en/fr/es + x-default (HTML only), `og:locale`(+alternates),
  translated title and description, JSON-LD `inLanguage`. Never a clue.
- Tests: chrome identical within a language, generated blocks fresh in three folders, pagers and side menus, SEO block
  on every sitemap page with titles unique across languages, reciprocal hreflang, `lang` = folder, publish resolves
  all links, no game table or cast name on FR/ES pages, "In the game" titles = that language's chapter titles, parity;
  `t()` coverage (every literal has FR/ES entries, same `{vars}` and tags, no stale keys); landing tests on three
  pages; refusals and help lines in FR/ES. `monitor.js` counts the language folders, `pageLabel` adds (FR)/(ES).
- ASCII rule scoped to English files; CLAUDE.md says FR/ES files are UTF-8 NFC.

## 5. Phases (each ships on its own)

**P0. Terms sheet** (`docs/i18n/terms.md`, owner approves): names, recurring terms (clerk, report, wire, register,
fence), chapter titles, place-name rule, LIKE key nouns per chapter, translator rules (keep `**`/`*`, backticked
tables, `{placeholders}`; never emphasise a clue value; telegrams uppercase ASCII; humanizer). Ships nothing.

**P1. Infrastructure, English unchanged except step-1 hashes.** Normaliser fold and stop words, three-language
`date_forms`, `hashes()` fix and howto salt, `i18n.js` with every module's literals in `t()`, `asset()`, `films_dir`,
`?season` redirect, howto save by language, `translate_db`/`localised`/`--lang` with the new self-checks, publish
relinking, `colour_learn.mjs` language folders with alternates and switcher, parity and coverage test scaffolds.
Identity check: an English-to-English overlay gives byte-identical outputs; a pseudo-language `xx` proves every
visible string goes through `t()`. Writers: A `generate_db.py`, `plot.py`, `test_generate.py`, `site/shared.js`;
B `site/*.js` but shared.js, `site/learn/*.js`, `test_site.mjs`; C `publish.mjs`, `colour_learn.mjs`,
`test_handbook.mjs`, `monitor.js`, `test_desk.mjs`.

**P2. Handbook FR + ES.** Done, live 2026-12-04 (owner reviewed FR; ES review applied, notes in `docs/i18n/es-review.md`). 19 pages per language (SQL, results, `data-*` untouched, reader comments translated);
`i18n/<lang>.js` for terminal, strict, exercises, tasks, handbook, consent, feedback, account; English pages gain
alternates and switcher; FR/ES footers link English privacy until P5. Two translators per language by page list, one
string-table owner per language, one integrator (colour_learn, generate_db, tests). Owner reviews FR; a Fable
reviewer checks ES read-only.

**P3. Game interface and story, published but hidden** Done 2026-12-05: live hidden at alephb.uk/ritz-affair/fr/ and /es/ over the English database (`chapters.json` `db: "../mystery"`), awaiting the owner's play-through. Made public later on 2026-12-05 (owner): noindex lifted, canonical, hreflang, og:locale, the landing switcher and the sitemap; the prologue follows the page language. (`noindex`, no sitemap, no switcher): `site/{fr,es}/index.html`,
game strings, `plot_{fr,es}.py`, `chapters.json` per language over the English database (needles fall back to English
until P4). Owner plays at the URL.

**P4. Database text, then public.** Database done 2026-12-05 (`db_fr.py`, `db_es.py`, own `site/<lang>/mystery.sqlite`, prologue per language, Shortcut check by hand per language; three new English ch1 shortcuts closed). Public since 2026-12-06 (owner): canonical, hreflang, sitemap, landing switcher. `db_{fr,es}.py` (cell maps, telegram phrases, LIKE map, film_lines), translated
needles, Shortcut check by hand per language, then lift noindex, sitemaps, hreflang, switcher on the English landing.

**P5. Privacy and films.** `site/{fr,es}/privacy.html` (owner review: legal text), footers switched;
`films_v2.py --lang fr|es` from `docs/mockups/films_<lang>.json` to `site/<lang>/video/` (local Mac only).
Status: done 2026-12-06 (films live; privacy humanized, approved by the owner and published the same day).

After each phase: CLAUDE.md, the spec's backlog, README (one line).

## 6. Risks and owner questions

Risks: new LIKE shortcuts in translated stories (sweep, non-vacuous traps, hand check); drift when English changes
(missing key/cell fails the build); repo growth (two 6 MB databases, films ~10-20 MB per language); FR/ES SQL differs
from English walkthroughs; accentless typing in `=` filters (categorical word rule).

Owner answers (2026-12-04):
1. Names translated (proposed in the P0 terms sheet, owner approves).
2. Proper nouns take their real accented spelling in FR/ES stories and data, as French (resp. Spanish) Wikipedia
   writes them (Place Vendôme, Opéra...). So a student must type the accents in `=` filters: stories print the
   exact spelling, the Shortcut and LIKE checks run on the accented data, and answer normalisation folds accents.
3. Bakery: same logic, words translated. A bakery per language (`bakery.py --lang`), the same rows, ids, numbers and
   structure, only text values translated; every example, task and exercise keeps its row count and meaning, its
   patterns (`LIKE 'B%'`, `length()`) adapted so the result keeps the same rows; result tables re-pasted per
   language (`bakery.py --paste` per folder); HandbookResults on three folders; the parity test compares row counts and
   numbers, not text.
4. FR/ES films MP4 only.
5. (default, recommended) every page accepts the English Part II code and any language's date.

Found in passing (fixed in P1): `hashes()`/`answer_forms()` read "name" from the English `answer_form`, so a French form
would silently drop the surname-alone answer; `howto_box` salts ignore language, so two languages' walkthroughs would
share a keystream.
