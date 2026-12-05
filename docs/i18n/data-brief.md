# Brief for P4: the game's database in French and Spanish (2026-12-05)

Read first: `CLAUDE.md` (the French/Spanish paragraph, Invariants, Shortcut check, Plot and data, Chapter 7),
`docs/i18n/terms.md` (sections 4-6 give every data value, clue word and telegram phrase: use them exactly),
`docs/i18n/game-brief.md` (P3 rules still hold), `generate_db.py` `translate_db`, `translate_telegram`, `cell_map`,
`language`, `build_lang`, and `plot.py` `localised`. Load the humanizer skill and apply it to every sentence you write.

P4 gives the French (resp. Spanish) learn game its own database: `site/<lang>/mystery.sqlite`, built by
`python3 generate_db.py` from the English seed-1912 database through `db_<lang>.py`. The page stops reading
`../mystery` once `db_<lang>.py` exists (`build_lang`).

## You own
`db_<lang>.py` (new), `plot_<lang>.py`, `site/<lang>/chapters.json`, `site/<lang>/mystery.sqlite` (generated, commit
them as the build leaves them). Never edit plot.py, generate_db.py, the English data, the other language or tests. If
the build needs a code change (a column `translate_db` cannot reach, a check that is wrong for your language), stop
and list it in your report with the reason.

## db_<lang>.py
- `CELLS = {table: {column: {english: translated}}}`: every distinct non-NULL value of each listed column must be
  mapped (the build fails on a missing one). Build long maps in code (e.g. a street map applied to
  `"<n> <street>"` drop-offs, an accent map over `person.name`), not by pasting thousands of lines. Columns: every
  text column holding words or Paris places (terms.md says which): `police_report` place/type/description/city,
  `interview.transcript`, `person` nationality/occupation (and name, accents only), the register/luggage/telegram
  names (accents only), `suite.view`, `bank_transaction.type`, `bank_account.bank` (accents only: Crédit Lyonnais,
  Société Générale), `train_ticket.destination`, `cab_ride` pickup/dropoff/currency, `address.street`,
  `telegram.office`/`recipient`/`sender` where they hold places, `room_service.item`, `lift_log.direction`,
  `guest_card` fields. Plates, times, trunk numbers, ids, amounts never change.
- `TELEGRAM = [(english phrase, translated), ...]` applied in order to `telegram.text` (longest phrases first);
  `VOCAB` = every word a translated telegram may hold (the build asserts no English word is left). Uppercase ASCII.
- `FILM_LINES`: the egg lines as the translated data quotes them (see `generate_db.FILM_LINES` and `site/badges.js`).
- Data: UTF-8 NFC, real accents on Paris places and names as terms.md writes them, no NBSP, no curly quote.
  Telegrams ASCII. A value one puzzle filters with `=` keeps the exact form the story prints.

## plot_<lang>.py, now
- `SQL_LABELS` (CASE labels, ch7's boxes), `LIKE` (every LIKE pattern in plot.py, solutions and traps, mapped to your
  data's words, keeping case as terms.md section 5 says), `DISCOVERY` (each chapter's needles in your data's words,
  same order as plot.py's discovery lists).
- Stories, objectives, WHERE, HOWTO, telegrams, cast notes: every data value a student may type now in your data's
  form (Place Vendôme, Opéra, livre/libra, bijoutier/joyero, the stone's name...). HOWTO prose names the values your
  SQL now uses.

## Checks (all must pass)
`python3 generate_db.py` (solutions, traps, discovery, LIKE traps match rows, the LIKE sweep, `check_data`, the
Part II code from the 9001 wire), `python3 -m unittest`, `node --test test_site.mjs test_handbook.mjs`. Then the
**Shortcut check by hand** on your database (CLAUDE.md's five tries, per chapter I-XII, in your language's words:
LIKE on every word the translated story offers, the obvious filters, the guesses). Each shortcut you find: close it in
your own files if a wording change does it; if it needs a decoy row or a trap in plot.py/generate_db.py, list it.

## Report
At most one screen: branch, files, test counts, shortcuts found and how each was closed or what code it needs, anything
unsure. Never paste raw output or file text. Stop any background shell before reporting. Commit messages end with
"Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>". Never push or merge.
