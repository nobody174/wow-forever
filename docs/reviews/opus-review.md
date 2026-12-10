# Outside review: site (2026-12-09)

Scope: the SITE only (the addon was not reviewed). Reviewed on a local copy of `main` at `dae8927`, served with
`python -m http.server`. Used: headless Chrome at 1440, 1280, 1024, 768 and 390 px (390 with phone emulation and
touch); the owner's Edge through Claude in Chrome for clicking through the pages; the same pages again with Wowhead,
zamimg, AHledger and WCLBox blocked, to see what they show when those services are down.

All checks were green before the review started: `run_tests.py` (35393 passed), `sync_topbar.py --check`,
`check_links.py`, `rehearse.js` (287 checks).

Findings are ranked by how much they matter to a player. "Verified" means it was seen in a browser or proven from
the code; "suspected" means the cause or impact was not confirmed.

---

## 1. Talent calculator: on laptops and tablets the trees do not fit
**What is wrong.** The calculator is the site's main tool, but it only works well on wide desktop screens.
- Between 701 px and about 1100 px wide, the three trees wrap into two rows (two trees, then the third below). Landscape tablets, small laptops and 125 % Windows scaling (a 1280 px screen gives about 1024 CSS px) all fall in this range.
- Even at 1280×800 the title, intro, divider, Talents/Legacy switch, class bar and hint use about 450 px before the trees begin. Only the top two or three rows of each tree show, and the fixed points bar covers the bottom 75 px.

**Evidence.** Verified. `talents.html#mage` at 1024×800: Arcane and Fire on the first row, Frost below. Edge at an
inner width of 1015 px showed the same thing. At 1280×800 the trees start at y≈450. The cause is
`talentcalc.css:20` (`.tc-trees{display:flex;flex-wrap:wrap}`) together with a fixed `--cell` size. The only
breakpoints are at 700, 520 and 360 px (`talentcalc.css:5-7, 76-80, 101`).

**Fix.**
- From 701 to 1180 px, shrink `--cell` and `--gap` until three trees fit in one row. For example, compute `--cell` with `clamp()` from the viewport width, so that `3 × (4·cell + 3·gap + tree padding) + 2 × 18 px ≤ 100vw − 32 px`. Keep the row on `nowrap`.
- Make the header shorter once a class is chosen. Put the Talents/Legacy switch, Rites and the class bar on one row, drop the divider, and move the "Click to add a point…" hint into the points bar.
- Check at 1024×768, 1280×720 and 1366×768: all three trees should show to at least row 5 without scrolling. Rerun `rehearse.js` and `layout`-style checks afterwards. Bump the `?v=` on `talentcalc.css` together with the others (hard rule 7).

**Effort.** Medium.

## 2. Professions, Crafters: lists can stay on "Sorting by slot…"
**What is wrong.** Each crafter card shows "Sorting by slot… (N items to look up)" and lists every recipe under
"Materials & other" until the WCLBox item lookups come back. In the owner's Edge this never finished: it was still
there after 10 seconds and after a reload, while the page made 157 requests to Wowhead for tooltips. In headless
Chrome with a fresh profile it finished after about 4 seconds at 1440 px, but was still waiting after 7 seconds at
390 px. There is no time limit and no message if it fails, so the waiting state can last forever.

**Evidence.**
- Verified that the hang happens (Edge, twice). The cause is suspected, not found.
- Code: `professions.html:1340-1350` (counts `waiting` and prints the message) and `professions.html:1366-1384` (`pumpMeta`, one request of 100 ids at a time, 350 ms apart).
- Suspects to rule out first:
  - WCLBox slow or rate-limited, with the 5 requests per second limit noted in the code.
  - Edge tracking prevention blocking `wowforever.wclbox.com`.
  - An item whose `r.id` is empty: `queueMeta` returns early for it, so it is counted as waiting forever.

**Fix.**
1. After about 6 seconds, or once the queue is empty, render with whatever is known: unknown items go under "Other", and the waiting line is replaced by "Some items could not be sorted" or by nothing.
2. In `slotSections`, do not count items with no id as waiting.
3. Log one line on the console when the WCLBox request fails, so the next report says why.
4. Test in Edge with tracking prevention on "Balanced" and on "Strict".

**Effort.** Small to medium.

## 3. Builds and Macros say "updated 2026-11-09" a month after the last update
**What is wrong.** The strip at the top of Builds and Macros shows "Client 1.60.x · updated 2026-11-09 · LIVE CLIENT".
The builds were rewritten on 8 Dec (commit `6d95134`, which has its own news entry). A player sees a date a month old
and thinks the builds are old.

**Evidence.** Verified. `data-version.json` says `"updated": "2026-11-09"`. `build.py:270-283` keeps the old date
unless the client version or the state label changes, so content changes never move it. `provenance.js` shows it on
both pages.

**Fix.** Set `updated` from the data itself:
- either the newest commit date (`git log -1 --format=%cs -- class-guides.js class-notes.js shaman.js talent-orders.js data.py`),
- or a hash of the generated files compared with a stored hash, changing the date only when the hash changes.

Keep the existing rule that a build on a new day with no changes leaves git clean.

**Effort.** Small.

## 4. Auction House: the previous search's prices stay on screen during a new search
**What is wrong.** Search "Linen Cloth", then type "Arcanite Bar". For about 3 seconds the status says "Fetching
prices…" while the table still shows the Linen Cloth rows and prices. A quick reader takes the wrong price.

**Evidence.** Verified in Edge, and in the code: `auction-house.html:343-344` only replaces the results when the
start page ("ledger") is showing. Otherwise the old rows stay until `render()` runs.

**Fix.** At the start of `search()`, when results exist, either clear `#res` to the "Searching the ledger…" line, or
mark it busy (`aria-busy="true"` and a dimmed style, for example a `.res.busy{opacity:.35}` token-based rule in
`pages.css`). Remove the busy state in `render()` and in the `catch`.

**Effort.** Small.

## 5. Addons page: a leftover download tray, and third-party addons hide what they do
**What is wrong.**
- A fixed bottom tray ("Selected · Select all · Clear · Download selected") is always on screen, but only one item on the page can be selected: our own addon. Its checkbox sits as an empty box on the left of the relic card. On a phone the tray covers about 60 px of every screen. It is left over from when several addons were downloaded from GitHub.
- Each third-party card shows only its name and "Download the WoW Forever (1.60.x) file on CurseForge". What the addon does is behind "Details". A new player scrolling on a phone cannot tell Questie from QuestieDB or CrateScope without opening ten panels.
- The "CurseForge" link is 55×13 px on a phone. The name button above it goes to the same place, so this is small.

**Evidence.** Verified at 390 px (screenshot) and in the code: `addons.html:227` (the only `pick-box`),
`addons.html:396-402` (the tray) and `addons.html:506-526` (the select and download logic).

**Fix.**
- Remove the tray, the checkbox and its script. Keep the single Download button.
- Move the first sentence of each `.note` into the always-visible `.ver` line, for example: "Quest givers and objectives on your map. Download the 1.60.x file on CurseForge." Keep the rest in Details.
- Rerun `rehearse.js` (a11y) and `check_links.py`.

**Effort.** Small.

## 6. The owner's GitHub write token is stored on pages that run Wowhead's scripts
**What is wrong.** "Owner login" (Group picks on Talents and Builds, prices and Crafters on Professions) stores a
GitHub token with Contents read and write in `sessionStorage`, or in `localStorage` with "Remember on this device".
Those same pages run third-party script:
- Wowhead's `tooltips.js` on Professions and Auction House.
- The `nether.wowhead.com` data scripts, loaded as `<script>`, on Talents and Builds.

Any problem in those scripts (a compromise, a malicious ad script, an XSS) can read the token. Contents write is also
enough to push an `r2f-v*` tag, and `release.yml` turns that tag into the addon zip that players download and run.
The storage origin `nobody174.github.io` is also shared with every other GitHub Pages site on the same account.

**Evidence.** Verified from the code (impact not tested):
- `talentsaved.js:51-61` and `professions.html:1507-1508` (`wf-owner-gh`).
- `professions.html:1635` (`tooltips.js`).
- `.github/workflows/release.yml:5-15` (any `r2f-v*` tag publishes).
- `docs/site-pages.md` already names the risk and accepts it because the token is scoped to one repo. This review thinks that scope is not small enough, because the repo also ships the addon.

**Fix, cheapest first.**
1. Add a GitHub tag ruleset so that only the owner, or nobody but CI, can create `r2f-v*` tags. Put the `release` job behind an environment that needs manual approval.
2. Remove "Remember on this device" (sessionStorage only).
3. Longer term: move `group-builds.json`, `prices.json` and `crafters.json` to a separate data repo, and scope the token to that repo only. Or do owner edits on a page that loads no third-party script.

**Effort.** Small for 1 and 2, medium for 3.

## 7. Personal email addresses are in the public git history
**What is wrong.** `CLAUDE.md` hard rule 5 says the Git identity is the noreply address. The public repo's history
still has 19 commits authored with the owner's personal address and 173 with a second personal Gmail address,
dated 2026-09-24 to 2026-10-11. Anyone can read them with `git log`. The addresses are not repeated in this report.

**Evidence.** Verified: `git log --format=%ae | sort | uniq -c`.

**Fix.** This is the owner's call, because it rewrites published history.
- Option A: `git filter-repo --mailmap` to map both addresses to the noreply address, force-push `main` and all tags, and tell anyone with a clone. Old copies (forks, caches) keep the old data.
- Option B: accept it, and turn on GitHub's "Block command line pushes that expose my email" so it cannot happen again. Do this in both cases.

The two tools `addon/tools/backup_wtf.py:16` and `restore_wtf.py:27` also hold a default local game path. That is
harmless, but it could read from an environment variable instead.

**Effort.** Medium.

## 8. Macros: an empty band above every macro, and the class row is wider than the page
**What is wrong.**
- Every macro panel has an empty band of about 60 px above the code box, because the round Copy seal (52 px) sits in a row of its own. On a phone this adds up to several screens of empty space over a class. It is the open backlog item "Macro panels without a description may show an empty band above the code (needs a screenshot)". The screenshots below confirm it for panels without a description.
- At 1440 px the ten class buttons stretch past the content column: they start at x≈168 while the column starts at x≈250.
- The Copy seal uses a hard-coded `#FFE9D6`, and "Copied" at 11 px nearly fills the 52 px circle (Edge saw it overflow).

**Evidence.** Verified: `macros.html` at 1440 and 390 px, first Priest panel. CSS in `template.html:271-275`.
`macros.html` is generated, so do not edit it.

**Fix.** In `template.html`:
- Position the seal absolutely in the panel's top-right corner, overlapping the code box border (for example `position:absolute; top:-18px; right:12px`), so no row is added. Leave the description row as it is when a description exists.
- Limit the class row to the content width (`max-width` like the search box, `flex-wrap:wrap; justify-content:center`).
- Replace `#FFE9D6` with a `theme.css` token, and show "Copied" as a check mark or a smaller word.
- Then run `python build.py` and the tests. Move the backlog item to CHANGELOG when done.

**Effort.** Small.

## 9. Talents opens on Hunter for every new visitor
**What is wrong.** A first-time visitor to the Talent Calculator gets the Hunter trees. That is the owner's class, not
a choice the visitor made. Builds asks "Choose your calling" instead, and Professions starts on Priest. A player of
another class first has to work out why they are looking at Beast Mastery. On Builds, choosing a class also does not
change the URL, so "send me the Warrior page" needs a spec link.

**Evidence.** Verified: `talents.html:263` falls back to `"hunter"` when `wf-my-class` is empty. The 390 px screenshot
with an empty profile opens on Hunter. The Builds URL behaviour was seen in Edge.

**Fix.**
- When no class is remembered and the hash is empty, show the class bar with nothing selected and a short "Pick a class to open its trees" line, the same empty state as Builds. Keep `wf-my-class` behaviour for returning visitors.
- On Builds, write `?class=<Class>` (already accepted by `check_links.py`) or `#<class>` when a class is picked.

**Effort.** Small.

## 10. Builds: Fury shows two stat orders that disagree
**What is wrong.** The Fury cheat sheet shows "Stat order (Wowhead)" with "Hit Chance until 9%", and a second "Method"
list with "Hit to 8% (our soft cap)" and a different order (Haste above Strength). Nothing says which one to follow,
or why they differ. Other specs with a second source may have the same problem.

**Evidence.** Verified in Edge. The data is in `class-guides.js`, Warrior → `sheets.fury`: `stats` versus
`others[["Method", …]]`.

**Fix.** When two sources disagree on a cap or an order, either pick one and say why in one line, or label the
second list "Alternative (Method): differs on the hit cap, 8 % vs 9 %". Scan every `sheets.*.others` entry for the
same kind of conflict.

**Effort.** Small (content).

---

## Good enough, leave alone
- **When services are down.** With Wowhead, AHledger and WCLBox blocked:
  - Talents says "Couldn't load the talent data from Wowhead right now" and links to Wowhead's calculator.
  - Auction House has a "Could not reach the price service" path.
  - Professions falls back to the site prices.
  - The only weak spot is that hotlinked class icons show broken-image boxes on Builds, Talents, Macros and the Home crests. An `onerror` swap to our own sigils would fix it; it is rare enough not to rank.
- **No horizontal scrolling.** None at 390 px on any of the ten pages, and none at 1440.
- **No errors.** No script errors and no broken local images on any page.
- **Page weight.** Fine once gzipped, which GitHub Pages does. Builds is about 150 KB of its own script and HTML, and Macros about 50 KB. Painting files are under 190 KB each.
- **Home.** The first screen at 1440×900: the title and two actions sit clearly in the right half over the art, and the layout stacks properly at 768 px. The version on Home matches Addons (0.95.0).
- **Professions BiS enchants and the cost tabs.** No prices cut off on a phone, the coin glyphs read well, and the AHledger credit is present on every price surface.
- **Shared chrome.** The top bar is identical everywhere, the footer and the phone drawer work, and the class colours stay readable.
- **Builds compact calculators.** Copy link, Reset and the spec tabs work.

## Could not check
- **The game.** Nothing here needs an in-game test: all findings are site-side.
- **A real phone or Safari.** Phone results come from headless Chrome's emulation at 390 px. The owner's Edge window would not go narrower than about 1015 CSS px (it reported success, but `innerWidth` stayed 1015), so no real-browser phone check was done.
- **The live GitHub Pages site.** The local copy at the same commit was reviewed instead. Cache headers and the real CDN were not checked.
- **Owner login flows** (Publish to group, Save as site prices, Crafters save). These need a token, which was not used, on purpose.
- **Screen readers.** Only the `rehearse.js` a11y audit (passed) and the tap-size probe were used. No NVDA or VoiceOver pass.
- **Whether game data is correct.** Talents, prices and recipes were out of scope per `DESIGN-BRIEF.md`. The Fury item is about presentation only.
