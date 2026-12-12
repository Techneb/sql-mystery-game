# LinkedIn post traffic, 2026-12-08 / 09

Read from GA4 (property 557203749, standard reports, nothing saved in GA) on 2026-12-09. Range 1-9 Dec 2026; 1-7 Dec is the week before the post. The 9th is partial: GA had hours 00-10 only (property time zone) when read.

## Headline

**GA shows no LinkedIn traffic.** Session source/medium for 1-9 Dec has no `linkedin`, `lnkd` or Organic Social row. The nine sources are (direct), google/organic, (not set), four school referrals (Teams, Schoology x2, Compass, westga.view.usg.edu) and chatgpt.com. The default channel groups are Direct, Organic Search, Referral, Unassigned and AI Assistant, with no Organic Social.

The totals don't show a bump either. Daily users on the 8th (95) sit inside the range of the week before (46-102) and below Monday the 1st (102). The hourly sessions on the 8th look like any other weekday.

Why LinkedIn visitors may be missing from GA:
- **Consent gate.** In a European time zone, GA loads only after a Yes on the statistics banner. The owner's LinkedIn network is mostly in France and the UK. Anyone there who ignored or declined the banner is not in GA at all. Before the post, UK + France were only ~4% of users, so GA has never seen much of Europe.
- **LinkedIn's in-app browser** often sends no referrer, so a click that is counted lands in (direct) / (none). That matches what we see: no LinkedIn row at all.
- **Ad blockers** block GA everywhere.

So for these two days the GA numbers are a lower bound and cannot pick out LinkedIn visitors. Questions 2 and 3 of the brief (landing pages, countries, devices and actions *of LinkedIn visitors*) can't be answered from GA. The tables below give the site-wide figures instead, where a LinkedIn bump would show if GA had caught one. LinkedIn's own post analytics (impressions, link clicks on the first comment) is the only direct measure of clicks.

## 1. Active users per day (all sources)

Daily active users, summed over device category (each user has one device per day).

| Day | Users | Desktop | Mobile | Tablet | New users (first_visit) | Sessions (session_start) |
|---|---|---|---|---|---|---|
| Mon 1 | 102 | 61 | 41 | 0 | 72 | 207 |
| Tue 2 | 83 | 49 | 34 | 0 | 66 | 194 |
| Wed 3 | 72 | 38 | 34 | 0 | 51 | 172 |
| Thu 4 | 84 | 49 | 35 | 0 | 64 | 179 |
| Fri 5 | 48 | 29 | 17 | 2 | 33 | 108 |
| Sat 6 | 46 | 23 | 22 | 1 | 33 | 101 |
| Sun 7 | 77 | 59 | 18 | 0 | 47 | 165 |
| **1-7 average** | **73** | 44 | 29 | 0.4 | 52 | 161 |
| **Tue 8 (post)** | **95** | 65 | 29 | 1 | 80 | 175 |
| Wed 9 (partial, to ~10:00) | 27 | 21 | 6 | 0 | 19 | 50 |

Users from LinkedIn (source contains linkedin or lnkd, any medium; Organic Social channel): **0 every day, 1-9 Dec.**

The 8th is 30% above the 1-7 average, but the weekend (5-6) pulls that average down. Compared with weekdays 1-4 (average 85), it is +12%, and it is below Monday the 1st. New users on the 8th (80) were the highest of the period, 8 more than on the 1st. That is a small excess that may include some post traffic, but it is within normal swing.

## 2. Landing pages, countries, devices (all sources)

Sessions by landing page (GA's `landingPagePlusQueryString`, grouped):

| Day | Game `/ritz-affair/...` | Handbook `/learn/...` | `/` | (not set) |
|---|---|---|---|---|
| Mon 1 | 150 | 32 | 3 | 25 |
| Tue 2 | 146 | 21 | 4 | 22 |
| Wed 3 | 123 | 32 | 1 | 18 |
| Thu 4 | 119 | 36 | 3 | 26 |
| Fri 5 | 79 | 21 | 2 | 8 |
| Sat 6 | 78 | 13 | 2 | 9 |
| Sun 7 | 110 | 37 | 1 | 21 |
| **Tue 8** | **112** | **49** | 2 | 35 |
| Wed 9 (partial) | 37 | 12 | 0 | 10 |

The handbook had its best day of the period on the 8th (49 sessions, against 13-37). The game did not. The alephb.uk home page is not in this property, so it can't be checked here.

Active users by country (a daily users sum, so a person active on two days counts twice). These are the countries most active on 8-9 Dec; page 2 of the report (15 rows of 1 user) was not read:

| Country | 1-7 Dec (sum of 7 days) | 1-7 daily avg | Tue 8 | Wed 9 (partial) |
|---|---|---|---|---|
| United States | 251 | 36 | 58 | 12 |
| India | 21 | 3 | 8 | 3 |
| Australia | 22 | 3 | 8 | 2 |
| Canada | 27 | 4 | 3 | 3 |
| Philippines | 16 | 2 | 2 | 1 |
| United Kingdom | 17 | 2.4 | 1 | 1 |
| France | 9 | 1.3 | 1 | 0 |
| Germany, Poland, Sweden | 5 | 0.7 | 3 | 0 |

The US on the 8th (58) is about Monday the 1st (54); the US share is school traffic (Schoology, Teams referrals). The UK and France, where a LinkedIn bump would show, have no rise.

Device split: see the table in section 1. Desktop was 65 on the 8th against a weekday average of 49, the only device that rose.

Hourly sessions (session_start) on the 8th, property time zone, compared with Mon 1 and Sun 7:

| Hour | 00-05 | 06-11 | 12-17 | 18-23 |
|---|---|---|---|---|
| Mon 1 | 57 | 34 | 62 | 54 |
| Sun 7 | 40 | 27 | 46 | 52 |
| Tue 8 | 47 | 32 | 39 | 57 |

No hour on the 8th stands out (max 15 at 22:00; the 1st has 18 at 01:00, the 2nd 18 at 20:00).

## 3. What visitors did (all sources, users per day)

GA "Total users" per event per day. The LinkedIn subset is empty, see the headline.

| Day | Pressed Investigate (`landing_begin`) | Opened a chapter (`chapter_open`) | Found the date, ch I step 1 (`step_solve`) | Solved a chapter (`chapter_solve`, any) | Ran an exercise (`exercise_run`) |
|---|---|---|---|---|---|
| Mon 1 | 14 | 18 | 5 | 6 | 4 |
| Tue 2 | 18 | 19 | 7 | 8 | 5 |
| Wed 3 | 13 | 16 | 0 | 3 | 4 |
| Thu 4 | 20 | 21 | 15 | 9 | 7 |
| Fri 5 | 8 | 9 | 4 | 4 | 6 |
| Sat 6 | 12 | 13 | 4 | 5 | 3 |
| Sun 7 | 17 | 19 | 5 | 7 | 8 |
| **1-7 average** | **15** | **18** | **6** | **6** | **5** |
| **Tue 8** | **7** | **10** | **7** | **8** | **9** |
| Wed 9 (partial) | 5 | 5 | 1 | 1 | 4 |

Chapter I solves on their own were not split out (`chapter_solve` by chapter needs a filter on the chapter parameter). `step_solve`, the first half of chapter I, stands in for it.

On the 8th fewer people started the game than on any weekday before (7 Investigate presses, against 13-20). More people ran exercises (9, the most of the period), in line with the handbook's best day. Event counts were high for the few who played (34 chapter_solve events from 8 users, 47 exercise runs from 9). A handful of engaged readers, possibly from the post, rather than a wave of new players.

## Completeness

- GA processing lag: the 8th should be complete or nearly so (read 2026-12-09). The 9th covers hours 00-10 only and will grow; reread it on 2026-12-10 or 11.
- Under-counting: Europeans without a statistics Yes, ad blockers and in-app browsers without a referrer. All of these hit LinkedIn traffic especially, so GA cannot measure this post. LinkedIn's own analytics (link clicks on the first comment) is the measure to use.
- Country sums exclude page 2 of the country x date report (15 rows of 1 user each).

## LinkedIn's own post analytics (read 2026-12-10)

Read in the owner's Chrome (Post analytics page, already signed in), about 1 day after posting.

| Metric | Value |
|---|---|
| Impressions | 2,139 (34% in network, 66% out of network) |
| Members reached | 1,351 |
| Profile views from the post | 27 |
| Followers gained | 5 |
| Reactions / comments / reposts / saves / sends | 26 / 1 / 0 / 8 / 1 |
| Top audience | Senior level 38%, Paris area 30%, 10,001+ employees 20%, tech 13%, data analysts 10% |

**Link clicks: not shown.** LinkedIn gives no click count for links in a personal post (only promoted posts and pages get one). The links are in the post body, not in the first comment: the game as `lnkd.in/eSrZrwMZ`, the handbook as plain `https://alephb.uk/learn`.

So there's no direct click figure. GA only gives an upper bound: at most about 20 extra users on the 8th. Out of 1,351 members reached, that is about 1.5% at most.

## Reread 2026-12-11

Read from GA4 (property 557203749, standard reports, nothing saved in GA) on 2026-12-11, when 8, 9 and 10 Dec were complete. The 1-7 Dec baseline is the table above. The 8th reads the same as it did on the 9th (95 users, 80 new, 175 sessions, the same event users), so GA had already processed it then.

### Headline

**LinkedIn now shows up in GA, as `linkedin.com / referral`: 10 sessions, 9 users, 8 of them new, all on the 9th and 10th.** There's no `lnkd` row and no Organic Social channel. GA files LinkedIn under Referral. None came on the 8th, the day of the post, and none came on 1-7 Dec. The 8th got nothing from LinkedIn because its visits arrived without a referrer and were counted as (direct). On the 9th and 10th a few clicks came from linkedin.com in a normal browser and did carry one.

**The bump did not hold.** Daily users went 95 (8th), 111 (9th), then 67 (10th), against a 1-7 average of 73. New users went 80, 87, then 49, against an average of 52. The 9th was the highest day of 1-10 Dec, but LinkedIn accounts for only 6 of its sessions. By the 10th, traffic was back to the baseline or under it.

### Daily totals

| Day | Active users | Desktop | Mobile | Tablet | New users (first_visit) | Sessions (session_start) | linkedin.com sessions |
|---|---|---|---|---|---|---|---|
| 1-7 average | 73 | 44 | 29 | 0.4 | 52 | 161 | 0 |
| Tue 8 (post) | 95 | 65 | 29 | 1 | 80 | 175 | 0 |
| Wed 9 | 111 | 86 | 25 | 0 | 87 | 182 | 6 |
| Thu 10 | 67 | 54 | 13 | 0 | 49 | 153 | 4 |

Sources on 9-10 Dec: (direct) 162 / 133 sessions, Teams referral 9 / 8, linkedin.com 6 / 4, google organic 4 / 6, (not set) 2 / 15, chatgpt.com 0 / 2, Compass 1 / 0. Over all of 1-10 Dec, linkedin.com is 0.6% of sessions (10 of 1,646).

### The LinkedIn visitors (source contains "linkedin", 1-10 Dec)

| Measure | Value |
|---|---|
| Sessions / users / new users | 10 / 9 / 8 |
| Landing page | game `/ritz-affair` 8, handbook `/learn` 1, (not set) 1 |
| Countries (users) | France 2, Israel 2, US 2, Ireland 1, Poland 1, UK 1 |
| Devices (users) | desktop 6, mobile 3 |
| Average engagement per session | 10 s |
| Pressed Investigate (`landing_begin`) | 3 users |
| Opened a chapter (`chapter_open`) | 3 users |
| Ran a query, solved a step or a chapter, ran an exercise | 0 |

Unlike the rest of the traffic, these visitors are European and Israeli. They looked and left: a third pressed Investigate and opened chapter I, but none ran a query.

### Countries (active users)

| Country | 1-7 daily avg | Tue 8 | Wed 9 | Thu 10 |
|---|---|---|---|---|
| United States | 36 | 58 | 69 | 34 |
| India | 3 | 8 | 8 | 5 |
| Canada | 4 | 3 | 4 | 4 |
| Australia | 3 | 8 | 2 | 1 |
| Israel | - | 0 | 7 | 1 |
| United Kingdom | 2.4 | 1 | 3 | 2 |
| France | 1.3 | 1 | 1 | 2 |
| Ireland | - | 0 | 0 | 2 |
| Macao | - | 0 | 3 | 0 |

The rise on the 8th and 9th is mostly US school traffic (direct and Teams). Israel's 7 on the 9th is new; 2 of those users came through linkedin.com. The UK and France stayed at 1-3 a day, inside their usual range, but the consent gate hides most of Europe (see Completeness above).

### Landing pages (sessions)

| Day | Game `/ritz-affair...` | Handbook `/learn...` | `/` | (not set) | GA total |
|---|---|---|---|---|---|
| 1-7 (7 days) | 801 | 191 | 16 | 129 | 1,134 |
| 1-7 daily avg | 114 | 27 | 2 | 18 | 162 |
| Tue 8 | 112 | 45 | 2 | 17 | 176 |
| Wed 9 | 123 | 47 | 1 | 13 | 184 |
| Thu 10 | 99 | 44 | 1 | 24 | 154 |

This read uses GA's Landing page report (`landingPage`, no query string), so the 8th reads 45 handbook sessions and 17 (not set) rather than the 49 and 35 in the first read. The handbook held at 44-47 sessions a day for all three days, against 27 a day before. The game held at its baseline. On the 10th the rows add up to 168, more than GA's total of 154. That is how GA reports it.

### What visitors did (Total users per event)

| Day | `landing_begin` | `chapter_open` | `step_solve` | `chapter_solve` | `exercise_run` |
|---|---|---|---|---|---|
| 1-7 average | 15 | 18 | 6 | 6 | 5 |
| Tue 8 | 7 | 10 | 7 | 8 | 9 |
| Wed 9 | 16 | 16 | 6 | 7 | 9 |
| Thu 10 | 12 | 12 | 5 | 6 | 12 |

Game starts were back to normal on the 9th, after the dip on the 8th. Exercise runners stayed above the baseline all three days (9, 9, 12 against 5), the same as the handbook's extra sessions. None of them came through linkedin.com.

### Conclusion

GA can see at most 9 users from LinkedIn and about 20 extra users a day on 8-9 Dec, and those extra users were mostly US schools. LinkedIn's own figures (1,351 members reached) are still the only measure of the post's reach. The handbook's extra 15-20 sessions a day over 8-10 Dec are the one change that lasted. GA can't tell how many of them came from the post.

## Update 2026-12-12 (GA through 11 Dec, LinkedIn reread)

LinkedIn post analytics, about 4 days after posting: 2,471 impressions (33% in network, 67% out), 1,564 members reached, 31 profile views, 5 followers, 31 reactions, 1 comment, 8 saves, 1 send. There's still no link-click figure.

GA active users per day (device rows added up; tablets are 0-2):

| Day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | **8** | **9** | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Users | 102 | 83 | 72 | 84 | 48 | 46 | 77 | **95** | **111** | 67 | 69 |
| Desktop | 61 | 49 | 38 | 49 | 29 | 23 | 59 | 65 | **86** | 54 | 45 |
| New users | 72 | 66 | 51 | 64 | 33 | 33 | 47 | 80 | **87** | 49 | 55 |

`linkedin.com / referral` shows up now: 6 sessions on the 9th, 4 on the 10th and 2 on the 11th, so **12 sessions in all** (none on the 8th). Most LinkedIn clicks probably reach GA as direct, or not at all (consent, in-app browser).

The 9th, a full day now, is the period's peak: 111 users, 86 of them on desktop. Not all of that is LinkedIn: `teams.public.onecdn.static.microsoft / referral` also sent about 9 sessions on the 9th and some on the 8th, 10th and 11th, which looks like the game shared in a Teams class or workplace. The rise on 8-9 Dec over the weekday baseline (about 85) is roughly 10 + 26 = **about 35 extra users across two days**. That is an upper bound for the post. By the 10th it was back to baseline.
