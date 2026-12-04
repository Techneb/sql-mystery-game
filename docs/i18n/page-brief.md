# Brief for the handbook page translators (P2, 2026-12-04)

Read before starting: `CLAUDE.md` (the handbook paragraph and the French/Spanish paragraph), `docs/i18n/terms.md`
(approved terms; use them exactly), `docs/superpowers/plans/2026-12-04-french-spanish.md` (P2), your language's
`site/i18n/<lang>.js` (labels the pages must match word for word) and `bakery_<lang>.py` (the bakery's words and, in its
top comment or docstring, every example whose pattern changes in your language). Load the humanizer skill and apply its
rules to every sentence you write.

## What you produce
- `site/learn/<lang>/<page>.html` for each page you own, copied from `site/learn/<page>.html` and translated.
- Only your own pages. Never edit English pages, `sitemap.xml`, other agents' pages, scripts or tests.

## Rules
- SQL stays English: keywords, functions, table and column names. Quoted values inside SQL use your bakery's words
  (`bakery_<lang>.py` VALUES); patterns follow the adaptations listed there. Reader comments (`-- ...`) are translated.
- Keep the markup: every `id`, class, `data-*`, the generated-block markers (`<!-- name: colour_learn.mjs -->` ...),
  script and style tags (paths one level deeper: `../` becomes `../../`, `./` stays for pages in the same folder).
- `<html lang="fr">` / `lang="es"`. Title, meta description, og/twitter text and JSON-LD prose translated; canonical,
  og:url and JSON-LD url point at `https://alephb.uk/learn/<lang>/<page>.html`; JSON-LD gets `"inLanguage"`.
- Result tables and `.refusal` blocks are never written by hand: after translating, run
  `python3 bakery.py --lang <lang> --paste <your pages>` (results from your language's bakery) and
  `node colour_learn.mjs` (colouring, menus, pagers, side menus, refusals, alternates and switcher). Commit the pages
  as those tools leave them; do not commit `sitemap.xml` or any page you do not own (restore them with git checkout).
- "Expected: N rows." and each exercise's row count must match the pasted result.
- Labels: use exactly the strings in `site/i18n/<lang>.js` for Show solution, Run, Solved, Warm-up / Practice /
  Challenge, the grammar section labels (STRICT_SECTIONS) and anything the scripts print. Date formats: French
  AAAAMMJJ / 'AAAA-MM-JJ', Spanish AAAAMMDD / 'AAAA-MM-DD'.
- "In the game" lines name chapter numbers and the translated chapter titles from `docs/i18n/terms.md`; never a clue.
- French: vous, a plain space (never NBSP) before `: ; ? !` if any. Spanish: tu, neutral international Spanish.
  UTF-8, NFC, straight apostrophes inside code; typographic quotes allowed in prose only.
- Names: the handbook is "Le Manuel du greffier" / "El manual del escribano"; the game "L'Affaire du Ritz" /
  "El caso del Ritz"; the desk "Le Greffe (enseignants)" / "La Escribania (docentes)" with its accent.

## Checks before you commit
`python3 -m unittest test_generate.HandbookResults`, `node --test test_handbook.mjs test_site.mjs`. A parity or
results failure on one of your pages is yours to fix; a failure that needs a change outside your pages (a test
assumption, e.g. the parity test expecting the same numbers where your language's example returns different rows):
leave it, and list it in your report with the page and the reason.

## Report
At most one screen: branch, pages done, test counts, anything left or unsure. Never paste raw output or page text.
Stop any background shell before reporting. Commit messages end with
"Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"; never push or merge.
