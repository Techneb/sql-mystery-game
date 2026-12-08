# Targeted replies to likely wrong answers (plan, 2026-12-08)

Status: plan only, nothing built. Motivation: the chapter II study (`docs/audits/chapter-2-dropoff-2026-12-08.md`,
gitignored): 47% of chapter II openers answer wrong at least once and get a generic "No.".
The concrete wrong values and the draft reply texts are in `docs/audits/wrong-answer-values-2026-12-08.md`
(gitignored: it quotes answers and planted values). This file names them by role only.

## 1. What exists already

- `answerVerdict` (state.js) returns step / early / solve / eve / wrong. Chapter I step 1 has the one targeted
  reply: `eve_sha256` (hashes of every spelling of the eve) -> `EVE_REPLY` and the "Filed Under the 17th" badge.
- Every other wrong answer goes to `judgeWrong` (app.js): `wrong_suspects` (plaintext normalised cast names ->
  one line each, shown only for suspects already met; shipped in chapters.json, translated in plot_fr/es) else a
  rotating `wrong_default`.
- A wrong answer always counts (`state.wrong`, taunt every third, GA `answer_wrong` at n = 1 and 3).

So the answer box is already an oracle for "wrong"; what is new is saying which part of the method was skipped.

## 2. Design

### 2.1 Data in plot.py: `misses`

One optional list per chapter (and in `step1`), next to `traps`. Name `misses`, because `wrong` (step 1's eve
spellings, `state.wrong`) and `decoys` (chapters.json, the badge's report id) are taken.

```python
"misses": [
  {"id": "no_night", "query": "SELECT guest_name FROM hotel_register WHERE ... ", "reply": "..."},
  {"id": "victim",   "values": ["{comtesse}"], "reply": "..."},
  {"id": "date_again", "dates": "theft_date", "reply": "..."},   # a short list of spellings of V[key], see 2.3
]
```

- `query`: run at build time on that build's database with `sqlite_sql` on a `strict_conn` (the terminal's
  semantics); every distinct first-column value is a wrong value. A miss query is written for the purpose, not
  copied blindly from `traps`: a `LIMIT 1` trap whose top rows tie must list every tied row (chapter II's
  register-wide dearest stay on the floor is a four-way tie today, so `LIMIT 1` would hash one name of four,
  picked by scan order).
- `values`: literal values, `.format(**V)`. `dates`: a `V` date key, expanded to its commonest spellings (2.3).
- `id`: a fixed ASCII slug, the only thing GA ever sees (2.5). `reply`: plot text, story rules (2.6).
- Order is precedence: a value produced by two misses belongs to the first.

### 2.2 Build (generate_db.py), one function `miss_hashes(conn, V, ch, lang)` called from `chapters_json` and `self_check`

For each miss: values -> for a name chapter `answer_forms(v, True)` (full and surname alone), else
`normalise(str(v))` -> minus the chapter's accepted forms (a naive query usually returns the answer among
others) -> minus values an earlier miss took. Then assert, failing the build like a trap that stops biting:

1. the set is not empty (the decoy still exists in the data: a reply can never outlive its row);
2. at most `MISS_MAX` (12) values (a reply for half a table is noise and an elimination aid);
3. no value is an accepted form of this chapter (`answer_forms` / `date_forms`), nor of step 1 for chapter I;
4. no normalised value is empty.

No change to `check_chapter`: misses are replies, not plot proofs. Learn builds only (compete: section 4).
`localised()` passes `misses[].query` through `sqlx` exactly like `traps`, so a French or Spanish build runs
the query with that database's literals on that database; the values are that language's own.

### 2.3 What chapters.json ships

Per chapter (and inside `step1`), learn only:

```json
"misses": {"replies": ["...", "..."], "ids": ["no_night", "victim"], "sha256": {"<hash>": 0, "<hash>": 1}}
```

- Hash = `sha(value)`, the same unsalted `sha256(normalise())` as `answer_sha256`, so the page reuses the hash
  it already computed. No salt and no per-language salt: the answer hashes beside them are unsalted, so a salt
  would protect a decoy better than the answer. Never a plaintext value.
- Plaintext replies, like stories, `where` and `wrong_suspects`. They ship for every chapter at once, so they obey
  the `where` rule (2.6). Alternative for the owner (D3): seal each reply under its wrong value with howto.js's
  key derivation. Not recommended: more code, a PBKDF2 per wrong answer, and the values are brute-forceable anyway.
- Size: about 45 replies and 150 hashes, roughly 12 KB per language before gzip, dates aside. `date_forms` gives
  791 spellings per date (`eve_sha256` is that long, about 52 KB): the three date misses of chapter I (two decoy
  dates, the date typed again at step 2) would add about 155 KB. So a `dates` miss hashes a short list only (the
  integer, ISO, d/m and d/m/y, the bare day, "the Nth", "N Month" in the three languages: about 20 per date), or
  chapter I's date misses are left out of v1 (D10).
- Step 1's `eve_sha256` and `EVE_REPLY` stay as they are (badge, tests, translations in place); new step 1
  misses sit beside them.

### 2.4 Page

- `state.js`: `missIndex(hash, ch, state)` -> index or -1, reading `stepOn(state, ch)?.misses` at step 1, else
  `ch.misses`. Pure, tested. `answerVerdict` is unchanged (still "wrong"; "eve" keeps priority).
- `shared.js`/`state.js`: `shapeMiss(norm, ch)` -> "number" when the chapter wants a name (`ch.shape == "name"`)
  and `norm` is all digits, "name" when it wants a number and `norm` holds no digit, else null. `shape`
  (name | number | other) is one new field per chapter, derived in the build from `is_name` and the normalised
  answer; it says no more than `answer_form` does. Two interface strings in app.js through `t()`. The shape
  reply is the same for every number or every name, so the right suite typed for the right guest gets exactly
  what any other suite gets: it confirms nothing.
- `app.js` `checkAnswer`, wrong branch, reply priority: eve > chapter miss > shape > `wrong_suspects` >
  `wrong_default`. Counting, streak, taunts, badges unchanged.
- No new saved state. Compete season files have no `misses` (and no `shape`), so the page needs no mode switch.

### 2.5 GA

Today `answer_wrong` fires only at n = 1 and 3. New event `answer_miss` {chapter, mode, kind}, `kind` = the miss
`id` or `shape_number` / `shape_name`, once per chapter and kind per page load (`trackOnce`), on top of
`answer_wrong`. `customEvent:kind` is already a registered dimension (query_fail uses it). The typed text is
never sent; the slug says the player typed one of a known handful of wrong values. Owner decision D5: this is a
category derived from an answer, closer to an answer than anything sent so far; privacy.html's wording
("never ... answers") stays true literally but the owner should read it. Monitor: a "TARGETED REPLIES" bar chart
per chapter on the Game view is a follow-up, not part of v1 (the Pivot table reads it meanwhile; add
`answer_miss` nowhere else).

### 2.6 Text rules for a reply (tests enforce 1-4)

1. Names the step skipped, never a property of the answer. Never an answer or withheld fact of this chapter or a
   later one, never a planted value, never an earlier answer quoted ("the date you found", not the date).
2. May repeat what the objective or this chapter's Where to look already says, nothing beyond it.
3. Never "you are close" / "the other one": no reply may say how many candidates are left.
4. Pure ASCII in English; one or two sentences, 160 characters at most; Ganimard to "clerk", as `EVE_REPLY`.
5. Humanizer pass (global rule) before the owner reads the English; FR/ES by the translator brief
   (`docs/i18n/page-brief.md`, `terms.md`), `plot_<lang>.py` `MISSES = {n: {id: reply}}` (`"1step"` for step 1),
   required by `overlay_missing`. The two shape strings go in `site/i18n/<lang>.js`.

### 2.7 Badges

None new (recommended). The existing eve badge is untouched. Optional (D6): one badge for walking into N
different misses; needs `state.misses`, docs/badges.md, and it rewards guessing.

## 3. Per chapter (roles only; values and draft texts in the audits file)

| Chapter | Misses (role of the wrong value) | n |
|---|---|---|
| I step 1 | (eve: exists) dates of the keyword decoy reports; the hour from the porter's statement typed as the date | 2 |
| I step 2 | Ritz thefts filed on the neighbouring days (the keyword decoys); that night's Ritz reports that are not thefts; that night's thefts elsewhere; the date typed again | 4 |
| II | the floor's dearest stay over the whole register (all tied guests); the victim; the other guests of the floor that night; the dearest stay in the house that night, another floor | 4 |
| III | pound fares from the square before dawn on other plate starts; the franc fare with the right start from the square; the cab from the other pickup; pound fares with the right start on the eve; the plate's start alone | 5 |
| IV | the theft-night drop-off; addresses visited twice that week; the cab's usual pickups; the plate typed again | 4 |
| V | the housemates with another trade; the trade typed instead of the name | 2 |
| VI | payee of the biggest single payment; payee of the biggest total; the other three-piece payee; the jeweller's own account; account numbers read off the payment wires | 5 |
| VII | the like-worded wires signed with the letter in the other boxes (the "night" guess among them); the suspect's own wire | 2 |
| VIII | the guest whose champagne was not his first order; the bottle typed instead of a name | 2 |
| IX | trunks on his servants' tickets; trunks on his own tickets | 2 |
| X | the gentleman himself; the regulars who crossed him (cast decoys); the six-night guest | 3 |
| XI | the other suite with as few lift rounds; the suspect with the longer, later silence; the robbed suite | 3 |
| XII | payee of the latest big transfer; the sender (either name); the jeweller | 3 |
| any | shape: a number where a name is asked, a name where a number is asked (2 generic strings) | +2 |

41 chapter replies and 2 generic ones. Chapters III, IV and VI get the most; their traps are the most numerous.

### Shortcut risk, chapter by chapter

- Low (the reply repeats the objective's own words): I step 2, V, VI, VIII, IX, X, XII.
- Medium, wording matters:
  - I step 1: with the eve reply already in place, a second reply about "another day" must not bracket the date
    from both sides. The draft says only that the date belongs to another report.
  - II: "the other guests of the floor that night" confirms the floor-and-night filter is right, leaving the
    price. Seven candidates, so guessing was already seven tries; the reply turns it into a method hint. D2.
  - III: the franc fare with the right start, from the square, is one of two rows of an obvious query; the reply
    must not say "the other one" nor name what distinguishes them beyond "the neighbour noticed one thing more".
  - IV: "twice that week" says the threshold is above two; the answer is the only address above it. Draft says
    "not often enough", no number.
  - VII: four wires carry the letter, one per box. Replies on three of them must not rank the boxes; the draft
    for the three like-worded wires is one shared line ("you guessed the hour: count the boxes"), which is what
    Where to look says. The letter typed alone gets no reply (it would confirm the suspect card's clue).
  - XI: two suites pass the naive lift count; the reply to the other one says no more than Where to look (three
    ledgers). The answer is already known from VIII (accepted).
- Rejected as leaks: a reply to the right street without its number (IV), to the right suite number where a name
  is asked (II, VIII: covered by the generic shape reply instead), to the signature letter (VII), to the account
  numbers along the chain (XII).
- Cross-chapter: replies ship for all chapters. Rule 2.6.1 and its test keep each inside its own chapter's
  published text; a reader of the JSON learns the shape of later traps, as the Hint constructs already tell.
- Brute force: decoy hashes are unsalted over small domains, like the answer hashes. Knowing a decoy removes one
  candidate; the answer hash already gives the answer to the same attack.

## 4. Compete (recommendation: no chapter misses in v1)

- A wrong answer costs a time penalty there and the session is timed against others: a reply that teaches
  mid-race changes the ranking toward whoever guesses decoys, and no season has been played with it.
- It needs its own data and text: `misses_compete` against `traps_compete` (about three per chapter, 24 replies),
  values per season (the build handles that), compete's own witnesses and shapes, and the seasons 1-20 story test.
- The generic shape replies cost nothing and could go to compete alone (`shape` in the season file). D4.

## 5. Tests to add

- test_generate.py: every miss has id (unique per chapter, `[a-z_]+`), reply and exactly one of query/values/dates;
  `miss_hashes` asserts (non-empty, <= MISS_MAX, never an accepted form) for seed 1912 and each language;
  no shipped miss hash is in `answer_sha256`, `step1.answer_sha256` or `part2_code_sha256`, and none of chapter I
  step 1's is in `eve_sha256`; reply text rules (extend `test_suspect_notes_where_and_howto_keep_their_secrets`
  and `test_no_story_quotes_an_earlier_answer` to `misses[].reply`; ASCII; length); the tie case (a miss query
  ending `LIMIT 1` fails unless its top value is unique); `Translated`: every language has every reply, same ids;
  no reply is readable as a value (chapters.json holds no miss value in plaintext: grep the normalised values
  against the file outside stories).
- test_site.mjs: `missIndex` (step 1 vs chapter, unknown hash, a compete file without `misses`), `shapeMiss`
  (digits for a name, a name for a number, plates and trunks never), reply priority in the wrong branch (eve
  first, miss before suspect line, default last), the pseudo-language test covers the two shape strings, i18n
  tables cover them, `answer_miss` sends a slug only (`ids` are literals from plot.py; grep that no call passes
  `norm` or `raw`).
- `plot_queries()` does not need the miss queries (build-only, never typed by a player).
- Docs with the change: CLAUDE.md (Badges / Terminal and chapter flow, GA event list), privacy.html only if D5
  says so (then fr/es with it), docs/badges.md only with D6.

## 6. Order of work

1. Owner decisions D1-D6, and the reply texts approved (English, after humanizer).
2. plot.py `misses` for chapter II only + `miss_hashes` + page + tests; ship; read `answer_miss` and the
   chapter II wrong-answer rate for two weeks.
3. The other chapters, then FR/ES overlays in the same push as their English (the overlay check fails otherwise).

## 7. Owner decisions

- D1. Scope of v1: chapter II alone first (recommended, it is the measured problem), or all twelve at once.
- D2. May a reply confirm a partial method ("right floor, right night")? Recommended yes for II, never where
  two candidates remain (III, VII, VIII, XI get method-only lines).
- D3. Replies in plaintext in chapters.json (recommended) or sealed under the wrong value.
- D4. Compete: nothing (recommended), shape replies only, or full `misses_compete`.
- D5. GA `answer_miss` with the miss slug: accept as "not an answer", or send only chapter and mode (no kind),
  or nothing. Does privacy.html get a sentence.
- D6. A badge for misses: none (recommended) or one.
- D7. The existing `wrong_suspects` lines fire in any chapter once a suspect is met, and two of them speak of
  later chapters' facts; a chapter miss now takes precedence where both match. Leave the rest as is, or review
  those lines under rule 2.6.1.
- D8. The texts themselves (audits file), and the wording of the two generic shape lines.
- D9. The audit's other chapter II proposals (objective "that night", Where to look naming the night rule) are
  independent of this plan and cheaper. On 2026-12-08 the working tree already holds both, uncommitted, from
  another session (plot.py, plot_fr.py, plot_es.py, site/chapters.json): the chapter II replies should be
  reread against the new objective once that lands, and chapter II measured again before v1's scope is fixed.
- D10. Chapter I's date misses: a short spelling list (about 20 hashes per date) or none in v1.

## 8. Risks

- GA cannot say which wrong answers are typed today, so the list is inferred from the data's shapes. Step 2 of
  section 6 measures it on chapter II before writing 40 more replies and 80 translations.
- Data drift: a noise or decoy change moves a miss value. The build recomputes hashes and fails on an empty or
  oversized miss, but a reply can become untrue silently when a row changes character (a "twice" address visited
  three times fails the plot first; a "housemate" turning jeweller would not). Keep reply wording tied to the
  query's own WHERE, and reread the audits file after any planting change.
- Elimination: section 3. The cap of 12 and "no count, no ranking" in the text are the guards.
- Translation load: 43 lines x 2 languages, each under the story rules; a late English edit blocks the build
  until both overlays follow.
