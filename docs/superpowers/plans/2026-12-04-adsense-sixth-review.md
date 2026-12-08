# AdSense sixth review (plan, 2026-12-04)

## Where we are

- alephb.uk refused a fifth time: "Needs attention, Low-value content", updated 2026-12-03 18:00 CET (AdSense > Sites).
  Policy centre: no current issues. ads.txt authorised.
- Refusals 1-5 (2026-10-11, 10-30, 11-12, 11-22, 12-03) were each answered by **adding** content: the handbook, the
  game's move to alephb.uk, the PostgreSQL article, the root content pass (About, Contact, 404, eight articles).
  None of it moved the verdict.
- The 2026-11-23 research (`docs/research/2026-11-23-adsense-forum-research.md`) ranked other levers that were
  skipped: ad units off app screens, a stronger home page, the mystery.alephb.uk bridge. Those are what is left untried.
- Today: alephb.uk home 200, about 780 words, 14 URLs in the root sitemap; mystery.alephb.uk `/` is the 16-word
  "The Ritz Affair has moved" bridge with no noindex (`publish.mjs bridgeHtml`, robots.txt allows all).

## Steps

Ordered by evidence and cost. Steps 1 and 2 are in this repo; step 3 belongs to the Supermain (alephb-site).

1. **Ad units off until approval** (this repo, one line). `site/stats.js` `AD_SLOT = ""`: `ADS_ON` turns off,
   so no `adsbygoogle.js` and no `<ins>` on the game or exercises, and the ad box shows the house ad alone; consent falls back to
   the `#consent` banner (the path used before 2026-10-19). The account meta tag (`publish.mjs`) and ads.txt stay, so
   the site stays verified. Update the CLAUDE.md Ads lines and privacy.html (it describes the ads-on state).
   Reason: the game is an app screen whose prose sits in a closed `<details>`, the "screens without publisher content"
   pattern behind other game sites' refusals. Units are blank until approval anyway, so it costs nothing.
   Undo after approval: paste `1774964634` back.
2. **Retire or hide the bridge** (this repo, owner's call).
   - a) `noindex` on the bridge page (keep the save import). Cheap.
   - b) Retire it: the import has run since 2026-10-31 (five weeks); make `/` a plain Cloudflare 301 to
     alephb.uk/ritz-affair/ like every other path, and drop `pages.yml` and `publish.mjs bridge`. A returning player
     who never came back since October loses the old-origin save.
   Recommended: a) now, b) after approval.
3. **Home page as the showcase** (Supermain, alephb-site). A plain top navigation bar (Articles, The Clerk's Handbook,
   The Ritz Affair, About), real paragraphs saying what AlephB is, the handbook presented as the main content, links
   to the articles. Reviewers judge the root and sample a few links from it.
   Changed 2026-12-08 (owner): the home page opens with The Ritz Affair (alephb-site 26efd4b); the handbook stays in
   the top nav and footer only. Kept as is for the sixth review; its recrawl was requested 2026-12-08.
4. **Consolidate, do not add.** No new pages this round. Check the root sitemap and the learn sitemap list only pages
   worth reading; consider noindex on near-duplicate pages if an audit finds any (Supermain for the root).
5. **Wait, then request.** Once 1-3 are live, check Search Console shows the home page recrawled; request the sixth
   review 2-3 weeks later (about 2026-12-22 to 2026-12-29). Never remove and re-add the site.

## Not doing

- More articles or words: five rounds of adding did not help; the research's one detailed approval came from
  restructuring.
- Another ad network (Criteo declined 2026-10-24): a fallback only if the sixth review fails.
