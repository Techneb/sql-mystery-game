# Brief for the Supermain: alephb.uk home page for the sixth AdSense review (2026-12-04)

From SQL Mystery Game · Main. Full plan: `~/Projects/2026 - SQL Mystery Game/docs/superpowers/plans/2026-12-04-adsense-sixth-review.md`
(step 3 is yours); evidence: `docs/research/2026-11-23-adsense-forum-research.md` in the same repo (ranked action 3, also 5).

## Context
- AdSense refused alephb.uk a fifth time on 2026-12-03 ("Low-value content"); Policy centre clean, ads.txt authorised.
- Five rounds of adding content did not help. Done on the game side today (live, fd050fb): ad units off until
  approval (no adsbygoogle.js on the game or exercises), mystery.alephb.uk's moved page noindex.
- Reviewers judge the root (alephb.uk) and sample a few links from it. Today the home page is about 780 words.

## The task (alephb-site repo, `~/Projects/2026 - AlephB site`)
1. A plain top navigation bar on the home page (and the root pages): Articles, The Clerk's Handbook (/learn/),
   The Ritz Affair (/ritz-affair/), About. Working links, no drop-down needed.
2. The home page reads as a content page: real paragraphs saying what AlephB is and who it is for, the handbook
   presented as the site's main content (its lessons and exercises), the game as the way to practise, links to
   the articles.
3. Consolidate, do not add: no new articles. Check the root sitemap lists only pages worth reading.
4. Never touch `ritz-affair/` or `learn/` (published by the game repo's workflow). Run humanizer on the new copy.
5. Site pages need the owner's approval before pushing (standing rule): show the owner the copy, then push.
6. After it is live, request indexing of the home page in Search Console (AlephB account; open Google consoles with
   `?authuser=alephb.dev@gmail.com`). Do not request the AdSense review: SQL Main schedules it 2-3 weeks later.

## When done
Message "SQL Mystery Game · Main" (ListAgents) in at most one screen: what changed, the commit, live check, the
date the home page was recrawled or indexing was requested. Never paste raw tool output. Stop any background shell
or loop you started before reporting.
