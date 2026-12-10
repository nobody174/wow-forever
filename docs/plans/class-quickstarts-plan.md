# Class quick starts: plan

Goal: every class and spec gets a short, visual **quick start** page for a new player (icons, "what to press",
totem/pet/stance rows, the beginner talent tree, macros to copy), like the three Shaman pages shipped on 2026-12-09.
Do it **one task at a time, slowly**. Nothing is pushed without the owner's go-ahead.

Status of this file: plan only. Active todo items live in `BACKLOG.md` (Shape B); this file is the long-form plan
and the decision log. Move finished work to `CHANGELOG.md` as usual.

## What exists (the templates)

| Page | Spec | Notes |
|---|---|---|
| `shaman-resto.html` | Restoration Shaman | + `shaman-resto-guide.html`, a long collapsible "library" guide |
| `shaman-enhancement.html` | Enhancement Shaman | rotation not tested at 60 yet |
| `shaman-elemental.html` | Elemental Shaman | rotation not tested at 60 yet |

Each quick start has the same sections: banner, "What do I press?" (icon rows per situation, arrows left to right),
"Before the pull" (buffs, totems, swaps), the big cooldown, other buttons, Talents (compact `TalentCalc` tree),
Macros to copy (read by name from `class-macros.js`, so they follow `data.py`), and a foot note on the numbers.
The long guide is a separate library page with collapsible cards. Owner feedback that shaped this (see memory
`newcomer-guides-visual-short`): too much text overwhelms newcomers, so quick start first, library second.

Known state of the code: the three pages were **generated from throwaway scripts that are not in the repo**, and each
page carries about 100 lines of inline CSS. Fixing one thing (e.g. caption size) meant editing three files.

## Scope

Classes left: Priest, Warlock, Mage, Rogue, Druid, Hunter, Paladin, Warrior. Specs (from `class-guides.js`):

| Class | Specs | Count |
|---|---|---|
| Priest | Discipline, Holy, Shadow | 3 |
| Warlock | Affliction, Demonology, Destruction | 3 |
| Mage | Arcane, Fire, Frost | 3 |
| Rogue | Assassination, Combat, Subtlety | 3 |
| Druid | Balance, Feral DPS, Feral Tank, Restoration | 4 |
| Hunter | Beast Mastery, Marksmanship, Survival | 3 |
| Paladin | Holy, Protection, Retribution | 3 |
| Warrior | Arms, Fury, Protection | 3 |

25 specs, plus the 3 Shaman specs done. Class order everywhere: Priest, Warlock, Mage, Rogue, Druid, Shaman, Hunter,
Paladin, Warrior.

## Principles

1. **Quick start for a newcomer, library second.** Icons and arrows over prose. A page should be understood in 30
   seconds. A long "library/how-to" page per spec is a later, separate task, never part of a quick start.
2. **Facts come from sources, not memory.** See "Research method". Mark anything not tested in game as "not tested".
   The owner tests in game; teammates only tell the owner. When the owner confirms or corrects something, record it
   (page foot note, `docs/site-pages.md`) and fix the page.
3. **Same design system.** Tokens from `theme.css`, no new hard-coded colours, no Blizzard art (zamimg spell icons are
   the accepted exception), 3 frame tiers, bronze buttons, radius 2px. Class colour from `nav.js` `COL`.
4. **Single source of truth for macros.** Never type a macro into a page; read it by name from `class-macros.js`
   (generated from `data.py`). If a good macro is missing, add it to `data.py` (macro rules in `docs/macro-rules.md`),
   run `python build.py`, then use it.
5. **One page per task**, finished and reviewed before the next starts.

## Proposed order of work

0. **Task 0: make it a template, not copies.** Before any new class (see "Task 0" below).
1. **Task 1: Shaman hub** (`shaman.html`, three spec cards + shared Shaman info). It proves the hub pattern.
2. Then one class at a time. Suggested order, simplest and most popular first, Druid last because it has four roles
   and forms: Hunter (hub already exists as `hunter.html`), Mage, Warrior, Rogue, Priest, Warlock, Paladin, Druid.
   The owner can reorder.
3. Within a class: spec pages first, then the class hub, then repoint the class crest and the Home page links.
4. Afterwards, separately: long library guides per spec (Resto's `shaman-resto-guide.html` is the model), Elemental
   leveling table, "tested in game" badges once the owner confirms.

## Task 0: template and tooling (do first)

- Move the generator into the repo: `tools/gen_quickstart.py` reading one data file per spec
  (`tools/quickstart/<class>-<spec>.json` or a Python dict), with fields: class, spec, tagline, accent colour,
  situation rows (label, ordered spells with captions), pre-pull rows, big cooldown, other buttons, talent code
  or name preset, macro names with their one-line "when", level table (optional), source list, "checked on" date,
  "tested in game" flag.
- Move the repeated inline CSS into one shared `quickstart.css` linked after `theme.css`. Bump its `?v=` on every
  page that links it, together (like the `talentcalc` rule 7 in `CLAUDE.md`).
- Regenerate the three Shaman pages from data and check they look the same (diff, then browser review).
- Add `tools/check_quickstart.py` (or extend `check_links.py`): every macro name exists in `class-macros.js` for that
  spec; every icon URL answers 200 (needs network, so optional flag); the talent code or preset decodes to the
  stated split. Wire into CI only if the owner agrees.
- Document in `docs/site-pages.md`; list the new files in `tools/sync_topbar.py` automatically (it has a page list).
- Decide with the owner: keep hotlinking zamimg icons (what the site does today; the browser reviewer flagged it as
  a dependency risk) or cache a local copy. Default: keep.

## Research method (per spec)

Reuse what already worked on 2026-12-09:
- Wowhead Forever guide pages are readable with `curl -A "Mozilla/5.0"`:
  `wowhead.com/forever/guide/classes/<class>/<spec>/{overview,rotation-cooldowns,talent-builds,abilities}-pve-<dps|healer|tank>`
  plus the user leveling guides. Existing fetchers in `tools/class_guides/` (`fetch_wowhead.py`, `fetch_others.py`,
  `gen.py`, `orders.py`) already pull this data for `builds.html`; read them first and reuse rather than redo.
- Spell facts: `wowhead.com/forever/search?q=<name>` embeds spell ids, levels and ranks as JSON;
  `nether.wowhead.com/forever/tooltip/spell/<id>` returns `{name, icon, tooltip}` with the exact numbers and the
  **icon file name** (so icons for every class come from the tooltip, no guessing).
- Cross-check with Method (`method.gg/wow-forever/class-guides/...`) and wowforever.be. Note disagreements.
- Prefer newer tooltip data over a guide's prose (it was right where guides disagreed: Riptide, Totemic Call).
- Talent trees: reuse build codes from the BUILDS data (`class-guides.js`, `shaman.js`) with
  `TalentCalc.mountSync(el, raw, {cls, compact:true, code})`, or a `[[name, rank]]` preset when only names are known.
- Check `wow-dev-support-folder/06-findings-and-decisions/findings-ledger.md` first; add a ledger row for anything
  reusable (generalised, no duplication).
- Be wary of AI-written guides (the Copilot ones): they mix in Retail/TBC/Wrath features (Bloodlust, dual wield,
  Dual Spec, Totemic abilities that do not exist). Use them as a skeleton for structure only.

## Per-page workflow (every task)

1. Read the sources, list what is verified and what is not.
2. Write the data file, generate the page, check it against the template.
3. `python tools/sync_topbar.py --check`, `python tools/check_links.py`, `python addon/tests/run_tests.py`, and the
   new quickstart check.
4. Run the `browser-review` skill (`-Mode design -BlackBox`, `DESIGN-BRIEF.md` exists), at most 3 rounds, fix findings.
   Known limit: the reviewer's browser could not shrink below about 1070px in every run, so **phone width is never
   really verified**. The owner checks the page on a phone; consider fixing the reviewer script's emulation.
5. Stop and show the owner: what the page says, what is unverified, what the reviewer could not check.
6. Only after the owner says go: add the `news.json` entry (insert one line, never reformat the file), a
   `CHANGELOG.md` entry, update `BACKLOG.md` and `docs/site-pages.md`, commit (GitHub noreply identity, `Co-Authored-By`
   trailer from the session), push to `main`, confirm the push.
7. Leave `docs/drafts/` untracked (scratch).

## Risks and open questions

- **Facts drift** with patches. Every page carries "checked on <date>, patch <x>" and a "not tested in game" flag.
  Re-check when a patch changes the class (the October 8 and December 4 patches changed Shaman).
- **Different roles need different rows**: tanks (threat, cooldowns, taunt), healers (priorities), pet classes (pet
  rows), stance/form classes (stance, form switching). Design the row types once in Task 0, do not invent per page.
- **Class-specific resources**: combo points, rage, energy, soul shards, pets, aspects. Each needs a clear icon row.
- **Navigation**: class pages stay out of the top bar (rule from the Hunter hub). Entry points are the Home page
  and, later, the class hub. Decide with the owner whether the class crest in `nav.js` should open the hub.
- **Mobile**: icon rows wrap; test on a real phone.
- **Scale**: 25 specs is a lot. Keep each page small; resist adding sections.
- **Shaman hub**: see the decision below.

## Decision log

- 2026-12-09: quick start + separate library per spec, owner's call (memory `newcomer-guides-visual-short`).
- 2026-12-09: Totemic Call = moves totems to you, 30 s cooldown (tooltip data), not "specified location, 1 minute".
- 2026-12-09: Riptide is not consumed by Chain Heal; only the first target gets +25%. Owner tested.
- 2026-12-09: page-level facts use "tested in game" only when the owner has confirmed them.

---

## Kickoff prompt for a new chat

Copy everything below into a fresh Claude Code chat opened in the `wow-forever` project folder.

```
You are working in the wow-forever repo (Road to Forever, a static GitHub Pages site plus a WoW Forever addon).
Read CLAUDE.md first and obey its hard rules. Then read docs/plans/class-quickstarts-plan.md completely: it is the plan for
this task, including the research method, the per-page workflow and the decision log.

THE BIG TASK
Make a short, visual "quick start" page for a new player for every class and spec, using the three Shaman pages shipped
on 2026-12-09 as the template: shaman-resto.html, shaman-enhancement.html, shaman-elemental.html. Read all three
(HTML, inline CSS, script) and docs/site-pages.md sections for them before doing anything. Owner feedback that shaped
them: a newcomer wants icons, "what to press when", the talent tree and macros to copy, not walls of text. The long
text lives on a separate "library" page later. Same art, theme and design system as the rest of the site (theme.css
tokens, no new hard-coded colours, no Blizzard art, zamimg spell icons are fine).

HOW WE WORK
- ONE task at a time, carefully and slowly. Finish and get my review before starting the next. Never start the next
  task on your own. Never commit or push until I say "commit and push".
- Before each task, tell me in 5-10 bullets what you will do and which files you will touch. After it, tell me what is
  verified, what is not, and what the browser reviewer could not check.
- Facts come from sources, never from memory: Wowhead Forever guides and tooltip data (curl works), Method,
  wowforever.be, and the existing tools in tools/class_guides/. Mark anything I have not tested in game as "not tested".
  AI-written guides I paste may contain Retail/TBC/Wrath features that do not exist in Forever: treat them as structure
  only, say what is wrong with them, and verify every claim.
- Macros are never typed into pages: read them by name from class-macros.js (generated from data.py). If a needed
  macro is missing, add it to data.py following docs/macro-rules.md and run python build.py.
- After user-facing changes: python tools/sync_topbar.py --check, python tools/check_links.py,
  python addon/tests/run_tests.py, then the browser-review skill with -Mode design -BlackBox (max 3 rounds; its browser
  cannot test phone width, so I will check on my phone). Read only, never let the reviewer edit files.
- Planning files are Shape B: BACKLOG.md = active todo, CHANGELOG.md = shipped, ROADMAP.md = someday. When shipping,
  add one line to news.json by inserting it (do not reformat the file; it has CRLF line endings), update CHANGELOG.md,
  BACKLOG.md and docs/site-pages.md. Use the GitHub noreply identity and the Co-Authored-By trailer.
- Leave docs/drafts/ untracked.

START WITH TASK 0 ONLY (see "Task 0" in the plan): the three Shaman pages were generated from throwaway scripts that
are not in the repo and each carries about 100 lines of inline CSS. Turn that into a proper template:
tools/gen_quickstart.py plus one data file per spec, a shared quickstart.css (version-bumped together on every page that
links it), regenerate the three Shaman pages from data and show me they look the same, and add a check script
(macro names exist, talent code decodes to the stated split, icons answer 200). Propose the data format to me BEFORE
writing the generator, wait for my OK, and do not build any other class yet.

After Task 0 is approved and pushed, I will tell you which task comes next (the plan suggests the Shaman hub, then Hunter,
Mage, Warrior, Rogue, Priest, Warlock, Paladin, Druid). Ask me anything that is genuinely my decision (for example
whether to keep hotlinking zamimg icons, or what the class crest should link to). Otherwise pick sensible defaults and
tell me.
```
