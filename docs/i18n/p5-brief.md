# Brief for P5: privacy notice and films in French and Spanish (2026-12-06)

Read first: `CLAUDE.md` (the French/Spanish paragraph; the privacy.html invariant; Closing films under Terminal and
chapter flow), `docs/i18n/terms.md` (names and terms: use them exactly), `docs/superpowers/plans/2026-12-04-french-spanish.md`
(P5). Load the humanizer skill and apply it to every sentence you write for readers.

## A. Privacy notice (`site/fr/privacy.html`, `site/es/privacy.html`)
- Copied from `site/privacy.html` and translated: same structure, ids, sections, links and facts, nothing added or
  dropped. It is legal text: say exactly what the English says (what leaves the browser, to whom, how long, how to
  refuse), no softening, no new promise. Product and company names stay (Google Analytics, Cloudflare, Anthropic,
  GitHub Pages). French vous, Spanish tú as the interface; dates in the language's form.
- `<html lang>`, translated title and description, self canonical `https://alephb.uk/ritz-affair/<lang>/privacy.html`,
  hreflang en/fr/es + x-default on all three privacy pages (reciprocal), paths one level deeper. The English page's
  header nav, footer and back link translated in the same markup.
- Switch every French (resp. Spanish) page's privacy links to its own notice: the game page's footer and consent
  banner (`site/<lang>/index.html`), every handbook page in `site/learn/<lang>/` (footer and consent banner), and any
  privacy link a script prints for that language (`site/i18n/<lang>.js`, the account and feedback dialogs).
  English pages unchanged.
- `site/sitemap.xml`: add the two pages. Tests (`test_handbook.mjs`): extend the existing privacy and SEO checks to
  the two pages, and add one parity check: same `id`s and the same number of sections, lists and links as English,
  so a later change to the English notice fails until the translations follow.

## B. Films (`docs/mockups/films_v2.py --lang fr|es`)
- The films keep their English voices; French and Spanish get their own subtitles, cards and name captions, burned in
  like the English. Add `--lang` to `films_v2.py`: the texts (cards, names, subtitles, narrator lines) come from
  `docs/mockups/films_<lang>.json` keyed by the English text, a missing one fails. Write both JSON files from
  terms.md (the stone is la Larme du ciel / la Lágrima del cielo; story register: vous / usted). Keep each subtitle
  short enough for its time on screen.
- Build MP4 only to `site/<lang>/video/part1.mp4`, `part2.mp4` and the posters `part1.jpg`, `part2.jpg` (as the English
  ones are made). Clips are in the main checkout's gitignored `assets-source/` (absolute path
  `/Users/techneb/Projects/2026 - SQL Mystery Game/assets-source/`); never commit anything from there. Then
  `python3 generate_db.py` sets `films_dir` to `video/`. Check a frame of each film per language (a subtitle, a card)
  by extracting stills and looking at them.
- English films unchanged (byte-identical).

## Checks and report
`python3 generate_db.py`, `python3 -m unittest`, `node --test test_site.mjs test_desk.mjs test_handbook.mjs
test_backend.mjs`, all green. Commit on your branch (messages end with the Co-Authored-By line for your model:
"Claude Fable 5.2" or "Claude Opus 5.5" <noreply@anthropic.com>); never push or merge. Never resize a browser window.
Report at most one screen: branch, files, test counts, anything unsure (for A: every sentence where the translation
had to choose a legal meaning). Never paste raw output. Stop any background shell before reporting.
