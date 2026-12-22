# Honor tab plan (PvP tab rework)

Status: plan, nothing built. Written 2026-12-21, revised the same day after reading four community addons.

Replaces the Alterac Valley reputation tracker on the PvP tab (`addon/RoadToForever/UI/PvP.lua`, data in
`AlteracValley.lua`) with an honor and rank tracker. The owner is Exalted with the AV factions, so the
reputation countdown has no job left.

## Goals

The tab answers these questions:

1. How much honor (and how many rank points) did the last match give?
2. What is the average honor per match in each battleground?
3. What is the best way to earn honor, and the best way to earn rank points?
4. Where am I against the weekly cap?
5. What is my rank, and what does the next rank need?
6. What should I do next?

## What the four reference addons showed

Looked at 2026-12-21 (folders in Downloads): WarlordRank Forever 5.6.0 (MIT), VoidHonor (GPL-3.0),
ForeverPvPLeaderboards 1.0.9, PvPRating 2.1.45. We take **facts and ideas only, no code**: VoidHonor is GPL-3.0
and cannot be copied into this repo, and we write our own in our own style.

These are third-party claims, so each one is checked in game (Step 0) before the design relies on it.

**How PvP rank works on WoW Forever (as the addons describe it):**

- Rank is **not** classic standing. It is a renown-style progression, "PvP Rank Points", read through
  `C_MajorFactions` with faction id **2800** (`GetMajorFactionProgressionInfo` / `GetMajorFactionData`,
  thresholds from `GetTotalReputationForRenownLevel`). Ranks 1 to 14, **24,750** rank points in total.
- Per-rank cost: R1 750, R2 900, R3 1,050, R4 1,200, R5 1,350, R6 1,500, R7 1,650, R8 1,800, R9 1,950, R10 2,100,
  R11 2,350, R12 2,500, R13 2,650, R14 3,000.
- A **weekly cap** limits how many rank points count. The cap is a rank (`currentWeekProgressiveMaxLevel`) and
  rises every week, over a ten-week season, up to Rank 14.
- **Honor** is a separate currency (**id 1792**, cap **25,000**), spent at PvP vendors.
- Most rank points come from the **Field of Honor weekly quests** (500, 750, 1000, 1500 and so on). The quest
  amount is read from the quest, not guessed.
- Battlegrounds give fewer rank points than people expect: about **100 for a win and 25 for a loss**, **150 / 35**
  in the weekly bonus battleground. **Alterac Valley gives honor only, no rank points.**
- The game does not say how many rank points a win gives, so the addons work it out from your own matches.
- Events that fire on a change: `CURRENCY_DISPLAY_UPDATE`, `UPDATE_FACTION`, `MAJOR_FACTION_RENOWN_LEVEL_CHANGED`,
  `PLAYER_PVP_KILLS_CHANGED`. Bursts are read once, half a second later.

**Ideas worth taking:**

- *Did it count?* A log of every change to rank points and honor, with the cause, and a plain reason when
  something gave nothing (at the cap, or Alterac Valley).
- *Room this week:* how many rank points still count, shown as weeklies and wins left.
- *One "Next:" line* saying what to do now (turn in a weekly, queue, or stop: you are at the cap).
- Per-battleground averages and **honor per hour**, counted from entering to leaving so a `/reload` inside does
  not break it.
- Progress bars for next rank, weekly cap and Rank 14, with an ETA in matches, hours and days.
- Milestone and weekly-cap-reached messages, rank-up message.
- Honor shop (what you can buy now, what to save up for) and a list of PvP quests: good, but later.
- Out of scope: battleground call boxes, win predictor, bounty and sightings, leaderboards and anything that
  talks to other players or to a website.

## Step 0: confirm the facts in game (partly done)

First probe run 2026-12-21 on the release client (ledger rows C30 and C31). **Confirmed:**

- Honor is currency 1792, `maxQuantity` 25,000, **no weekly honor limit**. `totalEarned` and `quantityEarnedThisWeek`
  stay 0, so we track gains ourselves from snapshots.
- Rank is major faction 2800. `GetMajorFactionProgressionInfo(2800)` gives rank (`renownLevel`), points into the rank
  (`renownReputationEarned`), the cost of the next rank (`renownLevelThreshold`), `maxLevel` 14, `weekNumber`, and the
  **weekly cap as a rank** (`currentWeekProgressiveMaxLevel`: 12 in week 7, 11 the week before, so it rises one rank
  a week). The rank table matches the addons exactly (750 to 24,750 in total).
- Weekly cap in points = the rank table at the cap rank. Week 7 cap = rank 12 = 19,100 points in total. Total points
  of a character = table[rank] + points into the rank (owner: rank 2, 895 / 1,050, so 2,545).
- `C_Reputation.GetFactionDataByID(2800)` answers nothing: use `C_MajorFactions` only.
- Weekly reset: `C_DateAndTime.GetSecondsUntilWeeklyReset()` works (next one Wed 2026-12-23 about 04:00 UTC).
- Old getters still there: `GetPVPLifetimeStats` (honorable kills, then 6), `GetPVPSessionStats`,
  `GetPVPYesterdayStats` (honorable kills, contribution). Gone: this week, last week, `UnitPVPRank`, `GetHonorCurrency`.
- Weekly quests are "Field of Honor: Week N" (quest 96914 = Week 3).
- **Honor gain source** (watch log, 2026-12-22): `CURRENCY_DISPLAY_UPDATE` for 1792 carries the cause in its fourth value:
  **6 = honorable kill (about +1 honor each), 49 = objective (a flag capture gave +28)**. So kills are worth little and
  honor comes from objectives and the end-of-match bonus. Use this to split a match's honor into kills, objectives and
  the end bonus without guessing. Do not count kills with `PLAYER_PVP_KILLS_CHANGED` (it fires four times per kill).
- **Rank points did not move during a match** (970 on every line). They arrive in the end-of-match burst, so the live
  "this match so far" line is honor only.
- **The end of a match, in order** (Darkspear Islands, a loss): `PVP_MATCH_COMPLETE` (first value the winner, 0 here;
  second value **982 = match length in seconds**), `UPDATE_BATTLEFIELD_STATUS`, honor **+55** (source 49), then
  "You gain **25 Rank Points**" and rank points 970 to 995. A loss paid 55 honor and 25 rank points. A win is still
  unseen (the community addons say 100 rank points). Everyone also gets a "Darkspear Islands Mark of Honor" item.
- **Use the event, not a clock:** `PVP_MATCH_COMPLETE` gives the real match length and the winner. An end bonus is the
  honor change with source 49 that comes after it (a flag capture has the same source, +28, but comes before).
- Darkspear Islands mixes flag captures (+28 honor, +11 Theramore Expeditionary Force reputation), camps and resources.- Rank points are **not in the currency list** (it shows only Honor Points), but a currency **Rank Points, id 3468**
  exists, but only as a label on quest rewards: `GetCurrencyInfo(3468)` answers `quantity=0`, `maxQuantity=0`,
  `discovered=false`, no weekly fields. **Rank points can only be read through faction 2800** (rank plus points
  into the rank, so total = table[rank] + earned). Per-match rank points = the change in that total.
- A weekly pays **300 honor and 750 rank points** ("Field of Honor: Week 4", quest 96915). Its objective is a count
  of one battleground type, readable as `numFulfilled / numRequired`. Week 4: "Complete 3 Arathi Basin
  Battlegrounds"; week 5: "Kill 25 players in Arathi Basin". The objective changes every week, so the tab shows the
  quest's own objective text and progress, nothing hard-coded. Quest ids run in steps (96914, 96915, 96916 for weeks 3 to 5).
- The second value of `GetPVPLifetimeStats` is the classic rank number, renown rank + 4 (6 at rank 2, 7 at rank 3).
  Not worth showing.

**Consequence for the design:** the weekly cap only matters near the cap. A character at 2,545 points with a cap
of 19,100 is far below it, so the tab shows "room this week" mainly as a bar and a number, and warns only when close.

**Still unknown (needs a battleground and a quest turn-in with `/r2f honorprobe watch`):**

| Question | Why it matters |
|---|---|
| Rank points per win and loss, normal and weekly bonus battleground (needs a watch log that runs to the end of a match and after leaving) | Pace and "best way to earn rank points" |
| Honor per win and loss per battleground, honor per HK | Honor averages |
| Do the weekly's rewards match what a turn-in really adds (750 rank points, 300 honor)? | Weekly block |
| Whether Alterac Valley gives honor only | "Did it count?" reasons |
| Whether "For Great Honor" (+10% honor) changes the numbers | Estimates |
| Which events fire for honor gain per kill (chat honor gain text) | HK honor |

No more probe builds needed: play one battleground and one weekly turn-in with `watch` on, and paste the lines.
Optional probe addition: print the reward fields of the Field of Honor quest in the log
(`C_QuestLog.GetQuestRewardCurrencies`, `GetQuestLogRewardInfo`) so the weekly's rank points can be read before
turning it in.

## Step 1: Readers

New `addon/RoadToForever/Honor.lua`, same style as `AV.Reputation()` (read-only, every call in `pcall`, the
`R2F.Util.isSecret` guard, nil when the game gives no answer, the tab then shows "-"):

- `Honor.Now()`: honor currency amount and its cap.
- `Honor.Rank()`: rank, rank points into it, rank points needed, total, weekly cap, from faction 2800.
- Snapshots are taken on the four events above. Honor gain is any increase. A drop is spending, never a loss.

## Step 2: Data model

New `R2FCharDB.honor`. The existing `av` table stays, so the AV history survives.

```
honor = {
  earned   = honor earned since tracking began,
  week     = { id = weekKey, honor = n, rp = n },
  today    = { day = dayKey, honor = n, rp = n },
  bySource = { bg = n, hk = n, quest = n, other = n },        -- honor and rank points, both
  perBG = { [mapId] = { name, wins, losses, winHonor, lossHonor, winRp, lossRp, winN, lossN, secs, hks } },
  log = { { when, bg, won, honor, rp, hks, kills, deaths, secs }, ... },    -- newest first, keep 100
  changes = { { when, kind, amount, cause, counted }, ... },               -- the "Did it count?" list, keep 50
  current = { bg, honor0, rp0, began, ended, won, kills, hks, deaths },
}
```

Migration: leave `av` alone. Rename the `avcount` toggle to `pvpcount`, copying the old on/off value across once.

## Step 3: Match tracking, all battlegrounds

Generalise the match lifecycle in `AlteracValley.lua` (enter, winner found, leave, book it) so it works for any
battleground. The map id comes from `GetInstanceInfo`, with a small table of known battleground ids and names.

- Honor and rank points for a match = value at leave minus value at enter, so the end-of-match bonus is included.
- HKs, killing blows and deaths come from the scoreboard (`readScore`).
- Changes outside matches go to `bySource` and into the "Did it count?" list with their cause: quest turn-in,
  world kill, or unknown.
- A change that gives nothing while below the cap is recorded as such, and the reason is shown (for example
  "Alterac Valley gives honor only").
- Keep `AlteracValley.lua` for AV-only things. The shared lifecycle lives in one place.

## Step 4: Numbers the tab computes

All from the log, not guesses, once there are enough matches.

| Answer | How |
|---|---|
| Last match | `log[1]`: BG, result, honor, rank points, honor per hour, HKs, duration |
| Average per BG | `winHonor/winN` and `lossHonor/lossN` per map, the same for rank points, plus overall |
| Honor per hour per BG | `honor / secs * 3600`, ranked. This is the "best way to earn honor" figure |
| Rank points per hour per source | Battlegrounds against Field of Honor weeklies. Ranked. This is the "best way to earn rank points" figure |
| Room this week | Weekly cap minus rank points counted this week, as weeklies and wins left at your own average |
| Next rank | Rank points to go, in matches, hours and days at your pace |
| Rank 14 | Same ETA to the end, and the earliest week it is possible |
| Honor cap | Honor now against 25,000 |
| Next: line | One rule-based sentence: weekly open, weekly in log, queue, or at the cap |

Until a battleground has about 3 wins and 3 losses, show "not enough matches yet" instead of a misleading average.
An optional small seed table of expected values (clearly labelled "estimate") can fill the gap. Its numbers come
from Step 0, never from memory.

## Step 5: Tab layout (`UI/PvP.lua`)

Window width stays 622. Top to bottom:

1. Header, the counter on/off box and its "off" hint (as now).
2. **Standing:** rank and next rank, rank points against this week's cap (bar), honor against 25,000, today,
   this week, the "Next:" line.
3. **Last match:** BG, result, honor, rank points, honor per hour, HKs, duration.
4. **By battleground:** matches, win rate, average win and loss honor and rank points, honor per hour. The best
   row is marked.
5. **Best way to earn:** two or three plain lines from the data, one for honor and one for rank points.
6. **Did it count?** the last few changes with cause.
7. **Recent matches:** When, BG, Result, Honor, RP, Time, KB, HK, Deaths. Ten rows.

That is a lot for one page, so the shape is three sub-pages (Standing, Battlegrounds, Matches) with the
same tab pattern the other panels use, as drawn in the mock above. Confirm with `layout_preview.py` once real widgets exist. Follow the design system: bronze
buttons, hairline/panel frames, one relic per screen, theme tokens only. Milestone and cap-reached messages go
through the existing alert code, nothing new.

## UI ideas (from the four addons, fitted to our design system)

Static mock: [honor-tab-mock.html](honor-tab-mock.html) (open it in a browser; buttons switch the state: weekly ready,
nothing pending, near the cap, inside a battleground). It uses the addon's own palette and fonts, real probe numbers
for the standing, and clearly marked sample data for matches. Not shipped.

**Take:**

1. **Three stacked bars:** Next rank, Weekly cap, Rank 14. Label left, "95 / 1,350 (7%)" right, quartile ticks, hairline
   border, bronze fill. On the Rank 14 bar a gold line marks this week's cap.
2. **A striped "pending" segment** on the Next rank and Weekly cap bars when a weekly is complete but not turned in
   (+750). Shows where you land before you click.
3. **A "Next:" strip** at the top: the one relic on the page. One sentence from rules: turn in the weekly, queue the
   best battleground, you are at the cap, or you are inside a match.
4. **Card grid** (panel frames): Honor of 25,000, Today, This week, Honorable kills.
5. **"Did it count?"** list: the cause next to each change, and a plain reason when a change gave nothing (at the cap,
   or Alterac Valley gives honor only).
6. **By-battleground table** with the best row marked, a click on a row filters Matches, and a tooltip per row.
7. **Outcome filter pills** (All / Won / Lost) with a "filter: X [x]" chip in Matches.
8. **Honest labels:** "not enough matches yet" and "estimate" until a battleground has about 3 wins and 3 losses.
9. **Live line** while inside a battleground: "This match so far: +312 honor".
10. **Rank roadmap tooltip** on the rank bar: ranks 1 to 14 with cumulative points and a line at this week's cap.
11. **Rank-up and cap-reached message** through our existing alert code, our own art only.

**Later (ROADMAP, not this release):** season recap card for screenshots; honor shop ("can buy now", "save up");
PvP quest list.

**Leave:** glossy bars, sparks, glows, gradients and corner accents (against "no new hard-coded colours, radius 2px,
one relic per screen"); embedding into Blizzard's PvP frame (taint risk); battleground call boxes, win predictor,
sightings, leaderboards and anything that shares data with other players or a website.

## Step 6: Wiring and housekeeping

- Slash commands: `/r2f honor` (summary), `/r2f honor reset`. Keep `/r2f av` and `/r2f av reset` working.
- Locale.lua: new `HONOR_*` strings; retire the `AV_*` and `PVP_*` ones the old block used.
- `RoadToForever.toc`: add `Honor.lua` before `UI\PvP.lua`.
- Rename the `avcount` registration to `pvpcount` (migration in Step 2).
- `addon/tests/run_tests.py`: update the checks that mention `avcount`, `PVP_` and `AV_`.
- Run `addon/tools/layout_preview.py --check` after any window change.
- Look for text about the AV counter in the site pages and the addons page.
- Shipping: move the BACKLOG item to CHANGELOG, add a plain-words entry at the top of `news.json`, keep `next`
  in step.

## Step 7: Tests

Unit tests (`addon/tests`):

- Gain and spend: an increase counts, a drop does not.
- Match booking: enter, win, leave gives the right honor and rank points, log entry and per-BG totals.
- Week and day rollover.
- Averages with zero matches are nil, not zero.
- "Did it count?" reasons (at cap, AV).
- Migration from `avcount`.

Owner tests in game, logged in `addon/dev/TESTING.md` (open tests only; confirmed ones move to
`COMPLETED_TESTING.md`): one battleground win, one loss, leaving early, a weekly turn-in, a world kill, a spend, a
relog inside a match, and the weekly reset.

## Order of work

1. Step 0 probe and answers (needs the owner in game).
2. Readers and data model (Steps 1 and 2) with tests.
3. Match tracking generalised (Step 3), AV still working.
4. Numbers (Step 4), then the new layout (Step 5).
5. Wiring, tests, owner testing, release (Steps 6 and 7).
6. Later, not in the first release: honor shop, PvP quest list.

## Open decisions

- All battlegrounds or AV only (recommended: all).
- Keep a small AV reputation summary, or drop it now that the owner is Exalted.
- Seed estimates for new battlegrounds: ship them, or wait for real data.
- One long tab or three sub-pages.
- Honor shop and quest list: after the first release, or never.

## Risks

- The addons' descriptions of the rank system matched the game on rank, thresholds and the weekly cap (probe, 2026-12-21).
  The per-match rank points and honor numbers are still unconfirmed until the battleground probe.
- Getters may return secret values or nil. Every read is guarded, as in the AV code.
- Per-hour figures are only as good as the match log, so early advice is rough and the tab says so.
- Do not copy code from the reference addons (VoidHonor is GPL-3.0). Use facts and ideas only.
- The working tree has uncommitted talent-panel changes. Land or stash them before starting.
