# Road to Forever — Visual Identity Review & Design Bible

Reviewed live 2026-12-04: Home, Builds (incl. Priest expanded), Talent/Legacy Calc, Professions, Auction House, Macros, Addons, Hunter Hub, Library Books. Inspected the CSS tokens directly.

> **Mobile caveat:** the browser window refused to resize below ~856px CSS width, so true phone layouts (≤430px) were **not** verified. Every mobile remark below is from tablet-width rendering plus the code structure. Check on a real iPhone before acting on them.

---

## TL;DR

The site is a **competent dark-navy utility site with one painting on the front page and a WoW font in the headings.** That's all it is right now. Apart from the homepage hero, nothing on it says "ancient tome". It says "nice Svelte dashboard with gold buttons". The homepage painting is the single strongest asset, and it is also wasted, because a flat UI floats on top of it. The talent calculator is the page with the most potential and the least atmosphere. **Fix order:** design tokens and materials first, then the talent calculator spec worlds, then the homepage, then the shared components, then content pages.

---

## Current tokens (as found)

```css
--bg:#0E1428; --panel:#161E38; --edge:#3A4468;
--gold:#FFD100; --text:#E6E2D6; --muted:#9AA0B8;
--serif: Marcellus; --sans: IBM Plex Sans; --mono: IBM Plex Mono;
border-radius: 6px everywhere
```

This palette is the root problem. **Navy plus pure #FFD100 yellow plus a 6px radius is the default "dark mode gaming dashboard" look.** Navy reads as tech and night. It does not read as stone, leather or parchment. #FFD100 is the UI yellow from WoW's *quest text*, and as a fill colour it reads as a Tailwind `yellow-400` button.

---

# PART 1 — Current design review

**Looks professional**
- Consistent tokens. Every page clearly uses the same system, which is rarer than it should be.
- The talent tree grid: correct icon sizes, rank badges, arrows, greyscale for unspent talents. Functionally it's faithful to the classic calculator.
- Class colours on the class tabs are correct (Shaman blue, Paladin pink, and so on).
- Library Books has the best information design on the site: route letters, steps, coordinates, progress milestones.
- The homepage painting (three adventurers walking toward a fortress) has a real sense of journey and matches "Road to Forever".

**Looks amateur**
- **Pill-shaped bright-yellow buttons** (active nav, Save Build, Saved builds 0, "Download selected"). This is the single most "generic web app" element on the site.
- **The homepage layout:** two small panel stacks pinned top-left, the title pinned top-right, and 60% of the painting under the fold with nothing on it. It looks like widgets dropped onto a wallpaper.
- **The emoji audio toggle** ("🔈 Unmute") with a pink dot next to it.
- **Google-favicon link lists** (Zockify, Wowhead…). Mismatched third-party favicons are a strong "bookmarks page" signal.
- **Footer** is a thin bar with "What's new 🔴": dev-blog energy.
- Mixed alignment: Builds and Talents are centred, Macros and Addons are left-aligned, and Addons stretches full-bleed with no max-width.
- The Auction House page is 80% empty navy below a single search row.

**Feels unfinished**
- Builds landing: "Pick a class above to see its builds." on an empty page. That empty state has no design at all.
- Hunter Hub: six small boxes in a 3+2 grid with an orphan gap.
- Addons: the "Our own addon" card is tiny, with a truncated title ("ROAD TO F…").
- The homepage meta description promises a countdown that isn't there.
- The class picker wraps to 8+1, leaving **Warrior orphaned on its own row** (Builds and Talents). It's very visible.

**Feels generic**
- Everything except the hero painting: navy panels, thin blue-grey 1px borders, segmented toggles, rounded inputs, Plex Sans. You could swap the content for a crypto dashboard and nothing would look wrong.

---

# PART 2 — Current UX review

- **Nav:** six equal-weight buttons, no hierarchy. "Talent / Legacy Calc" is the heaviest tool but looks identical to "Addons". There's no persistent class/spec context, so you pick Priest again on every page.
- **Home page IA is upside down.** The first things you read are *external* links (General Resources) and a sleeping-bag quest. The actual product (builds, talents, addon) sits in two small "New here?" cards.
- **Tools section mixes internal and external links** with no marker. Three of five links leave the site.
- **Builds page density:** once a class is open, the cheat sheet, filters (spec / content / sub-filters), search, build card, inline talent tree and action bar are all stacked. Five different button styles show on one screen (pill toggles, outline buttons, yellow fill, tag chips, segmented control). There is too much chrome for the content.
- **Talent calc:** the instruction text ("Click to add a point, right-click…") is fine. The summary bar (Build 0/0/0, Spent, Left, Level) is a long thin strip that's easy to miss; it should be the hero readout.
- **The Legacy perk toggle** sits above the class picker as a paragraph-heavy callout. It's an advanced option promoted to the top of the page.
- **Good:** copy-link sharing, saved builds, the Library checklist with progress, macros with one-click copy, and multi-select addon download. The functionality is genuinely strong.

---

# PART 3 — Current visual identity review

**Identity score: 3/10.** The ingredients are there (Marcellus serif, gold, class colours, one painting) but none of them are *committed to*.

| Ingredient | Status |
|---|---|
| Typeface | Marcellus is a decent Friz Quadrata stand-in, but it's used too thin and too small in nav buttons. No display/hero face. |
| Colour | Navy and yellow. No warmth, no material colour (bronze, stone, leather, parchment). |
| Materials | None. Every surface is a flat fill. |
| Frames | 1px border plus 6px radius. WoW UI is *all frames*. |
| Artwork | One painting on one page. Zero on the other 8+. |
| Iconography | Blizzard icons only. Good, but nothing of your own. |
| Motion | Not observed beyond default hovers. |
| Sound | An audio toggle exists, which is a great instinct, but it's presented as an emoji button. |

**Memorable:** the hero painting and the "Road to Forever" name. The name is excellent and should drive the entire identity. Nothing else is memorable.
**Forgettable:** every interior page.

---

# PART 4 — Major weaknesses (ranked)

1. **No material language.** Flat navy everywhere.
2. **The yellow pill button** is the dominant UI element and the least on-brand.
3. **Interior pages have zero art.** The fantasy lives on one page only.
4. **The talent calculator has no sense of place**, despite your spec art direction being the best idea in this whole project.
5. **The homepage composition** wastes the painting and leads with external links.
6. **Too many button and toggle styles** (5+). There's no component discipline.
7. **The orphaned Warrior row and the empty states** look like nobody checked the layout.
8. **Typography lacks a scale.** Body text at ~13–14px on navy feels small and grey; there are no drop caps, rubrics or flourishes.

# PART 5 — Major strengths

1. **Real, useful content:** builds, macros, BiS enchants, live AH prices, the Library route. This is what most fan sites lack.
2. **A coherent token system already exists**, so re-skinning is mostly a CSS job.
3. **The name "Road to Forever"** suggests a journey/pilgrimage metaphor you can hang the whole identity on.
4. **The per-spec art bible** (Infinite Ward, Everwatching Void…) is a genuinely premium idea. Almost no fan site does this.
5. **The hero painting style** (painterly, warm, Warcraft-adjacent) is a usable art target for the rest of the site.
6. **An in-game addon tied to the site** makes it a real companion app, not just a website.

---

# PART 6 — Page-by-page redesign

### Home
Rebuild as a **full-viewport "journey" hero** (see Part 9). External resources move to a "Fellow Travellers" shelf low on the page, or behind a drawer.

### Builds
- Class picker becomes a **row of 9 class crests** (circular icon in a bronze ring) on one line, using `grid-template-columns: repeat(9, 1fr)` on desktop and a horizontal scroll strip on mobile. No orphan row.
- Empty state: a large dimmed codex spread reading "Choose your calling" with the 9 crests arranged around a sigil.
- Once a class is chosen: a **class banner header** (class-coloured gradient, art, class quote), then spec tabs styled as **bookmarks/ribbons** hanging from the banner.
- The cheat sheet becomes a **parchment insert card** (light vellum on dark: the one place where light parchment works, because it's short).
- Build cards: a framed "page", a spec sigil in the corner, and stat priority as **numbered runic chips**.
- Collapse the filters into a single row and make the search box inline with it.

### Talent / Legacy Calc
See Part 10. Additionally: move the Legacy perk toggle into a small "Rites" settings popover.

### Professions
- Keep the table logic. Re-skin rows as **ledger lines**: a hairline gold rule between rows, a leather header band, and slot names (Neck, Back…) as **small-caps rubrics in the left margin**, like an illuminated index.
- The colour-dot cost indicators should become tiny coin glyphs (gold/silver/copper), which you already use for prices.

### Auction House
- Frame it as **"The Broker's Ledger"**: a goblin-brass frame, a search field styled as an engraved plate, and the empty state showing a ledger illustration plus three example searches as clickable chips. Never show an empty navy void.

### Macros
- Code blocks become **"scroll inscriptions"**: dark slate with a faint runic border, mono text in pale ice-blue, and the Copy button as a small wax-seal icon.
- Spell chips should show the spell icon (you have them via zamimg).

### Addons
- Constrain the width (max 1200px), centred.
- "Our own addon" gets a **hero relic card**: large, glowing frame, "Road to Forever" addon artwork, version as an engraved plaque.
- Third-party addons become a uniform grid of **tome spines** or equal cards. The sticky download bar becomes a carved stone ledge.

### Hunter Hub (and future class hubs)
- This should be the **flagship template for every class**: a full class banner, then 3 spec portals (using your spec art), then a grid of sections. Fix the 3+2 grid with a 3+3 layout or a 2-column one.

### Library Books
- Best content on the site, so give it the full treatment: **literal book aesthetic**. Each zone letter (A, B…) becomes an **illuminated drop-cap**, checkboxes become little book icons that "close" when checked, and the milestone track becomes a gilded progress rail with reward icons.

### Global footer
- A carved stone plinth: centred sigil, "Road to Forever" wordmark, and the links in small caps. Replace the emoji dot with a small glowing rune for "new".

---

# PART 7 — Visual design bible

## 7.1 Concept
**"The Undercroft Codex"**: a hidden archive beneath Stormwind where travellers' knowledge is bound into books. *Stone holds the book, the book holds the page, the page holds the knowledge.* Every UI element is one of those three layers.

## 7.2 Colour

```css
:root{
  /* STONE — page backgrounds */
  --abyss:      #07080B;  /* deepest void, vignette edges */
  --stone-900:  #0F0E0D;  /* base bg (warm near-black, NOT navy) */
  --stone-800:  #181614;
  --stone-700:  #23201C;  /* panels */
  --stone-600:  #302B25;  /* raised panels, hover */

  /* LEATHER — headers, bands, tabs */
  --leather-800:#2A1A12;
  --leather-600:#4A2C1C;

  /* METAL — frames & ornaments */
  --bronze-700: #5C4527;
  --bronze-500: #8C6A3C;  /* default frame */
  --gold-400:   #C9A45C;  /* primary accent (antique gold) */
  --gold-300:   #E8C77A;  /* highlights, hover */
  --gold-quest: #FFD100;  /* RESERVED: headings only, sparingly */

  /* PAGE — text */
  --vellum:     #E9DFC7;  /* body text */
  --vellum-dim: #A89C83;  /* secondary */
  --ink-faint:  #6E6555;  /* disabled */

  /* MAGIC — states */
  --arcane:     #7FB2FF;  /* links, focus ring */
  --fel:        #7CDB5A;  /* success / maxed */
  --blood:      #C2413A;  /* destructive / warnings */
  --rune-glow:  rgba(232,199,122,.35);

  /* ITEM QUALITY — use for tiers/rarity exactly */
  --poor:#9D9D9D; --common:#FFFFFF; --uncommon:#1EFF00;
  --rare:#0070DD; --epic:#A335EE; --legendary:#FF8000;
}
```

Rules:
- Background is **warm** black-brown, never blue. Navy dies.
- `--gold-quest` yellow only appears in **H1/H2 text**. Never as a button fill.
- Item-quality colours are sacred: use them only for rarity and tier meaning.
- Class colours appear only when a class is in context.

## 7.3 Materials and textures
| Material | Use | Implementation |
|---|---|---|
| Carved stone | page background | dark base + subtle noise (SVG `feTurbulence` or a 256px tiling webp, 4–6% opacity) + radial vignette to `--abyss` |
| Worn leather | nav bar, section header bands, tab strips | leather gradient + grain texture at 8% + inner shadow |
| Aged bronze | all frames | 2-stop gradient border (`--bronze-500`→`--bronze-700`) + 1px inner highlight `--gold-300` at 20% |
| Vellum | short insert cards only (cheat sheets, tooltips optional) | `#D8C9A3` with foxing texture, dark ink text |
| Arcane glass | modals, active spec panel | `backdrop-filter: blur(8px)` over art, 70% stone tint, spec-colour rim light |

Keep the textures **subtle**. If someone notices the texture, it's too strong.

## 7.4 Borders and frames
Three frame tiers. Never invent a fourth.
1. **Hairline:** 1px `--bronze-700`. Table rows, list dividers.
2. **Panel frame:** 1px bronze gradient + inner 1px highlight + **corner ornaments** (16px SVG filigree in each corner via `border-image` or 4 absolutely positioned pseudo-elements). Radius **2px max**.
3. **Relic frame:** double frame (outer bronze, 3px gap, inner gold), large corner pieces, top-centre gem/sigil. Only for hero items: the active talent tree, your own addon, the featured build.

Kill the 6px radius. Use **0–2px**. Classic WoW frames are square with ornamented corners.

## 7.5 Artwork placement
- **Home:** full-bleed hero painting (existing).
- **Class pages / builds header:** a wide class banner (21:6 aspect ratio) behind the class name, faded into stone at the bottom.
- **Talent calc:** spec environment art as the **background behind all three trees**. It fills the viewport, with a dark scrim (60–75%) so the icons stay readable.
- **Section dividers:** a single SVG ornament (horizontal filigree with a central diamond) between major sections.
- **Empty states:** always an illustration plus a sentence plus an action. Never blank.
- **Spec sigils** (Shield, Void Eye, Living Sun…): SVG, monochrome, tinted by spec colour. Use them in tabs, build cards, saved-build list, page corners and favicons per spec.

## 7.6 UI hierarchy
1. Art (mood)
2. Page title (gold-quest serif, large, with glow)
3. Relic frame (the focus object)
4. Panel frames (supporting content)
5. Hairline lists (data)

Only **one relic frame per screen.**

## 7.7 Navigation
- A **leather band** across the top with a bronze bottom edge and a centred wordmark sigil.
- Links are **small caps** Marcellus/Cinzel, letter-spacing .12em, in `--vellum-dim`. No button boxes.
- Active link: `--gold-300` text + a small glowing rune/diamond **under** it + faint top-down light.
- Hover: text brightens and a 1px gold underline grows from the centre (200ms).
- Primary tool (Talents) gets a subtle gem icon prefix, giving the nav its hierarchy.
- Mobile: hamburger → a slide-out "tome" drawer from the left with leather texture.
- Add a **persistent "Your character" chip** (class crest + spec) at the right of the nav, which pre-filters Builds, Macros and Talents.

## 7.8 Cards
- Panel frame, stone-700 fill, with an optional header band in leather containing the title in small caps.
- Card title: Marcellus 18–20px, `--gold-300`.
- Hover: frame brightens (`--gold-400`), 2px lift, a soft outer glow `0 0 24px var(--rune-glow)`. No scale bounce.
- Link-out cards get a small ↗ rune at the top-right so internal and external links are visibly different.

## 7.9 Buttons
| Type | Look |
|---|---|
| **Primary** | Square-ish (2px radius), **dark bronze gradient fill** (`#6B4E2A`→`#3E2C17`), 1px gold border, inner top highlight, gold-300 small-caps text. Like the WoW "Accept" button, but in bronze, not red. Hover: border glows. Active: pressed (inset shadow, 1px down). |
| **Secondary** | Transparent fill, bronze border, vellum text. |
| **Danger** | Same as primary but in an oxblood gradient. |
| **Icon button** | 32px square slot with a frame, like an action-bar slot. |
| **Toggle / segmented** | Looks like **tabs on a book's edge**: inactive tabs are recessed and darker; the active tab is raised and joins the panel below. |

Never use a pill. Never use flat yellow.

## 7.10 Inputs
- Recessed engraved plate: stone-900 fill, `inset 0 2px 4px rgba(0,0,0,.6)`, 1px bronze-700 border.
- Focus: border `--arcane` + an outer arcane glow (magic is "listening").
- Placeholder in italic serif, `--ink-faint`.
- Checkboxes: a small framed square; checked = a gold rune tick (SVG), not a system check.
- Selects: custom chevron in a bronze diamond.

## 7.11 Tooltips (most important component — copy WoW exactly)
- The **classic WoW tooltip**: near-black blue-tint fill `rgba(8,10,20,.94)`, 1px grey-silver border `#7F7F7F` with a lighter inner line, 3px radius.
- Title in the item/spell quality colour; rank line in white; description in `#FFD100`-ish gold for "use" text, white for stats, and `--fel` green for "next rank".
- Font: Plex Sans/Friz-like 13–14px, tight line-height.
- This is the one place where **pixel fidelity to WoW beats your own style.** Players instantly read it as "real".

## 7.12 Panels / layout
- Max content width 1240px, but backgrounds are always full-bleed (stone or art).
- Reduce white space: 24px section gaps instead of 48+. You asked for density, so use it, but **frame** the dense areas so they read as artefacts, not lists.
- Section headings: an ornament on the left, the title, and a hairline that runs to the edge.

## 7.13 Typography
| Role | Face | Size / style |
|---|---|---|
| Display (H1, hero) | **Cinzel Decorative** or **Cinzel** 700 | 48–72px, `--gold-quest`, `text-shadow: 0 2px 0 #000, 0 0 24px rgba(255,180,0,.35)` |
| Headings H2–H3 | **Marcellus SC** (or Cinzel 600) | 24–32px, `--gold-300`, small caps, tracking .04em |
| UI labels / nav | Marcellus SC | 13–14px, tracking .12em, uppercase |
| Body | **Alegreya Sans** or keep **IBM Plex Sans** | 16px (up from ~14), line-height 1.55, `--vellum` |
| Lore / flavour / quotes | **Alegreya** italic or **EB Garamond** italic | 17px, `--vellum-dim` |
| Data / macros | IBM Plex Mono | 13px |

Add **drop caps** (Cinzel Decorative, 3 lines, gold) for the first paragraph of guides and Library sections. Use rubric small caps in red-gold (`#B5653B`) for sub-labels like "STAT ORDER".

## 7.14 Hover states
- Everything interactive responds with **light**, not movement: a brighter border, a rune glow, text brightening.
- Talent icons: brightness 1.15 + a gold ring + the tooltip.
- Cards: a 2px lift is allowed. No scale.
- Cursor: optionally a custom gauntlet cursor (the WoW cursor) on desktop, with a fallback to default. It's a cheap, huge mood gain.

## 7.15 Transitions and motion
- Base: 180ms `cubic-bezier(.2,.7,.2,1)`. Page/spec swaps: 500–700ms.
- **Page load:** content fades up from 8px with a 40ms stagger; the hero title "inks in" (opacity plus a slight blur clearing).
- **Spec switch:** background art crossfades (600ms) while a flash of spec-colour light sweeps across the frame and the sigil rotates into place.
- **Point spent:** the talent icon desaturates → saturates with a short ring pulse; the tree's point counter "ticks" like a runic odometer.
- **Ambient:** slow particle dust or embers over hero art (canvas, 20–40 particles, pauses when the tab is hidden), with the effect varying by spec.
- **Respect `prefers-reduced-motion`**: disable particles and crossfades there.
- **Sound** (opt-in, which you already have): page-turn on navigation, a WoW-like "click" on talent points, ambient loops per spec at a low volume. Replace the emoji button with a small bronze horn/rune icon.

---

# PART 8 — How every class influences the design

Each class defines: **accent colour (Blizzard class colour)**, **frame metal**, **ornament motif**, **texture**, and **particle effect**. Each spec then defines the environment art, sigil and secondary hue.

| Class | Class colour | Frame metal | Motif | Ambient particles | Spec worlds (examples, extend your bible) |
|---|---|---|---|---|---|
| **Warrior** | #C69B6D | battered iron, rivets | crossed blades, chainmail | sparks / ash | Arms: *The Bloodied Field*; Fury: *The Endless Rage* (red storm); Prot: *The Unbroken Wall* |
| **Paladin** | #F48CBA | polished gold + white enamel | sun rays, libram | drifting light motes | Holy: *The Silver Hand*; Prot: *The Bulwark*; Ret: *The Ashbringer's Wrath* |
| **Hunter** | #AAD372 | wood + leather straps | antlers, arrows, paw | falling leaves / pollen | BM: *The Wild Pact*; MM: *The Far Sight*; SV: *The Snare and Steel* |
| **Rogue** | #FFF468 | blackened steel | daggers, coins, lockpicks | smoke wisps | Assn: *The Poisoned Chalice*; Combat: *The Duelist's Ring*; Sub: *The Unseen Hour* |
| **Priest** | #FFFFFF | silver + pearl | halos, candles | candle motes / void tendrils | Disc: *The Infinite Ward*; Holy: *The Eternal Dawn*; Shadow: *The Everwatching Void* |
| **Shaman** | #0070DD | stone + bone + copper | totems, elemental runes | rain / embers / earth flecks | Ele: *The Storm Caller*; Enh: *The Spirit Wolf*; Resto: *The Tidebinder* |
| **Mage** | #3FC7EB | arcane silver + crystal | sigil circles, astrolabe | arcane glyphs orbiting | Arcane: *The Infinite Nexus*; Fire: *The Worldforge*; Frost: *The Frozen Throne* |
| **Warlock** | #8788EE | blackened bronze + fel-green gem | skulls, chains, pentagrams | fel embers | Afflic: *The Rot Garden*; Demo: *The Twisting Nether*; Destro: *The Burning Pact* |
| **Druid** | #FF7C0A | living wood + vines | moon, leaves, claw | fireflies | Balance: *The Moon & Sun*; Feral: *The Hunting Moon*; Resto: *The Emerald Dream* |

### Implementation pattern
```html
<body data-class="priest" data-spec="shadow">
```
```css
[data-class="priest"]{ --class:#FFFFFF; --frame-metal:var(--silver); --motif:url(#halo); }
[data-spec="shadow"] { --spec-hue:#6B3FA0; --spec-glow:rgba(140,80,255,.35);
                       --spec-art:url(/art/priest-shadow.webp); --particles:"void"; }
```
Everything (frames, glows, tab underlines, scrollbars, the selection colour, even the favicon) reads from these variables. Switching spec = changing one attribute. That's what makes "entering a different world" cheap to build.

**Rules for spec art:** keep the **centre third darker/calmer** (the trees sit there), put the drama in the edges and the top, export 2560×1440 webp at under 350 KB plus a 640px mobile crop, and give each its own **dominant hue** so the switch is felt even when blurred.

---

# PART 9 — Homepage redesign concept: "The Road"

**Fold 1 (100vh) — The Gate**
- The existing painting, full-bleed, with a slow parallax (background moves at 0.3x).
- Top: the leather nav band, semi-transparent over the art.
- Centre-lower third: **"ROAD TO FOREVER"** in Cinzel Decorative, 72px, gold with glow. Below it, an italic flavour line: *"Every legend begins with a single step."* Below that, **live status as a stone plaque**: a green rune "The realm is open · Normal Alliance EU", linking to status.
- Two primary CTAs side by side: **[ Begin your build ]** (bronze primary) and **[ Install the addon ]** (secondary).
- Ambient dust particles, and a subtle scroll cue (a small descending rune).

**Fold 2 — The Crossroads (core tools)**
- A row of **4 large "portal" cards**, each with art: *Talents* (the tree glyph), *Builds* (crossed weapons), *The Road addon* (map/arrow), *Library Books* (open tome). Relic frame on hover only.
- Below: secondary tools as a **shelf of smaller framed tiles**: Professions, Auction House, Macros, BiS Enchants, Hunter Hub.

**Fold 3 — Choose your calling**
- 9 class crests in a ring or an arc. Hovering a crest tints the whole section in the class colour and shows a one-line class quote; clicking goes to that class's hub. This is the memorable moment.

**Fold 4 — Chronicle & Fellow Travellers**
- Left: "What's new" as a **chronicle log** (dated entries in a parchment column).
- Right: external resources as **sealed letters / signposts** with monochrome icons. Replace the Google favicons with uniform gold line icons and a ↗ glyph.
- The Cozy Sleeping Bag and other one-off guides become a "Traveller's Notes" carousel.

**Footer — The Plinth.**

Remove: the top-left floating panels, the emoji unmute button, and coloured favicons.

---

# PART 10 — Talent calculator redesign: "The Spec Sanctum"

**Layout (desktop)**
```
┌ leather nav ─────────────────────────────────────────────┐
│ [class crest strip — 9 crests in ONE row]                │
├──────────────────────────────────────────────────────────┤
│  ◆ SPEC ART BACKGROUND (full-bleed, crossfades) ◆        │
│                                                          │
│   ┌ Discipline ┐  ┌ HOLY (active) ┐  ┌ Shadow ┐          │
│   │  sigil      │  │ relic frame    │  │ sigil   │       │
│   │  tree       │  │ tree           │  │ tree    │       │
│   └ 21 pts ─────┘  └ 30 pts ────────┘  └ 0 ──────┘       │
│                                                          │
│   ╔══ Ledger: 21/30/0 · 51 spent · Lvl 60 · [Copy][Save] ╗│
└──────────────────────────────────────────────────────────┘
```

**Key ideas**
1. **The "dominant spec" drives the world.** Whichever tree has the most points sets `data-spec`, so the background, glow, particles and title change. With 0 points, the world is the neutral class sanctum (class art). Investing points in Shadow literally pulls you into the Void. That is your "feel the switch" moment, and it's driven by play, not just a tab.
2. **Each tree is a framed tome page.** The header shows the spec **title** ("The Everwatching Void"), the sigil, and the points. The dominant tree gets the relic frame and the spec-hue rim light; the others are dimmed to 80%.
3. **Talent slots = action-bar slots:** a 44px icon in a bronze square frame with an inner shadow. States:
   - *Locked:* greyscale, 50% opacity, no frame glow.
   - *Available:* full colour, a faint gold frame.
   - *Partial:* gold frame and a rank badge in a small dark plaque, e.g. "2/5".
   - *Maxed:* **green** rank text (WoW convention) plus a soft spec-hue glow.
   - Prerequisite arrows: a gold-filled arrow when satisfied, otherwise grey.
4. **Points ledger as the hero readout:** a big carved bar at the bottom (sticky): the split in Cinzel 28px, a 51-point **progress rail** with notches every 5 points (tier unlocks), and level required. Copy / Save / Reset as bronze buttons.
5. **Tooltips** use a pixel-faithful WoW style (7.11).
6. **Sound:** a soft "click" per point and a deep chime on maxing a talent. Opt-in.
7. **Saved builds** become a slide-out **"Bound Builds" grimoire** from the right edge: each save is a book spine with the spec sigil and colour.
8. **Legacy mode** = a different material: legacy view gets the same layout but in an *older* palette (sepia/bronze, "faded ink"). It's a mode switch you can *feel*.

**Mobile (needs real-device verification)**
- Show one tree at a time, with the 3 spec sigils as swipe tabs at the top.
- The art background is blurred and darker for readability.
- A sticky bottom ledger: points plus actions.
- Tap a talent → a bottom-sheet tooltip with large −/+ buttons (you already have this concept; frame it).

**Readability guardrails:** a scrim of at least 60% behind the trees, and icon contrast checked on the brightest art (Holy, Fire). Particles never render behind the tree area.

---

# PART 11 — If this were my project: order of work

### 1. Design tokens & material system (1–2 sessions)
Replace `:root` with the bible palette, add the stone noise and vignette, kill the radii, and build the 3 frame tiers, the button set and the input style as CSS components. **This alone takes the site from "SaaS" to "artefact" on every page at once,** and every later step depends on it. Remove the pills and flat yellow on the same day.

### 2. Talent calculator "Spec Sanctum" (biggest identity win)
Set up the `data-class`/`data-spec` variable system, wire the dominant-spec world switching, and build the framed trees, the sticky ledger and WoW tooltips. Start with placeholder gradients per spec before the art exists, so the architecture ships independently of the artwork pipeline. Then add the art spec by spec, starting with **Priest (your flagship trio) and Mage**.

### 3. Homepage "The Road"
Full-bleed hero with a centred title and CTAs, a portal row, and the class crest ring. Demote the external links. Highest first-impression impact for modest work.

### 4. Shared chrome: nav, footer, class picker, empty states, sigils
Leather nav with the persistent character chip, the one-row crest picker (fixing the Warrior orphan), the plinth footer, illustrated empty states (Builds, AH), and an SVG sigil set for all 27 specs (generated in a consistent line style).

### 5. Content pages re-skin
In this order: Builds (class banners and parchment cheat sheets), Library Books (illuminated tome; it deserves it), then Macros (scroll inscriptions), Professions (ledger), Addons (relic card), AH and the Hunter Hub as the class-hub template. Add ambient particles and opt-in sound last, as polish.

**Do not** start with the artwork. Art on top of the current navy UI will look like the homepage does now: a beautiful painting with a web app glued on it. Materials first, then art.

---

# PART 12 — Claude Code handoff

This file lives at `docs/reviews/2026-12-visual-identity.md`. Run **one phase per session**. Review the deployed result on desktop and on your iPhone before starting the next phase.

## Master prompt (paste at the start of each session, then name the phase)

```
Read docs/reviews/2026-12-visual-identity.md fully. It is the design bible for a visual identity
overhaul of this site (Road to Forever, WoW Forever fan site, GitHub Pages).

Rules:
- VISUAL ONLY. Do not change features, data loading, URLs, localStorage keys,
  build-sharing link formats or the addon. If a visual change needs a JS change,
  keep it minimal and say so.
- Work ONLY on the phase I name below. Do not start later phases.
- All design values go through CSS custom properties defined once (Part 7.2).
  No new hard-coded colours in components.
- Keep it vanilla HTML/CSS/JS (no frameworks, no Tailwind, no build step).
- Respect prefers-reduced-motion. Keep text contrast at WCAG AA minimum.
- Fonts from Google Fonts only (Cinzel, Cinzel Decorative, Marcellus SC,
  Alegreya/Alegreya Sans, IBM Plex Mono). Textures as small generated SVG/webp
  in /assets/ui/, each under 60 KB.
- No Blizzard art, logos or trademarked frame assets copied. Build frames and
  ornaments as our own SVG/CSS. Spell/item icons via the existing zamimg usage
  are fine.
- Follow CLAUDE.md hard rules: topbar CSS only via tools/sync_topbar.py then
  python build.py; never hand-edit macros.html (style it via template.html);
  bump ?v= on talentcalc.js/.css, talentsaved.js, legacycalc.js together.
- Before coding: list the files you will touch and your plan in 5–10 bullets.
- After coding: test every page at 1440px and 390px width, fix layout breaks,
  then write a short report to docs/reviews/2026-12-visual-identity-progress.md (what changed, what's
  left, any deviations from the bible and why). Commit per logical step.

Phase to do now: <PHASE N>
```

## Phases

| # | Phase | Scope (see review part) | Done when |
|---|---|---|---|
| 1 | **Foundation** | New `:root` tokens (7.2), stone bg + noise + vignette (7.3), 3 frame tiers (7.4), buttons (7.9), inputs (7.10), typography scale (7.13), hover/transition base (7.14–7.15). Remove all pill shapes and flat-yellow fills site-wide. | Every page already looks "stone & bronze" with no layout changes. No navy left. |
| 2 | **Talent calculator** | Part 10: `data-class` / `data-spec` variable system (Part 8), dominant-spec world switching with **gradient placeholders per spec** (no art yet), framed trees, talent slot states, sticky points ledger, WoW-style tooltips, one-row class crest strip, mobile one-tree view. | Spending points in Shadow vs Holy visibly changes the whole page mood. |
| 3 | **Homepage** | Part 9: full-bleed hero, centred title + CTAs, status plaque, portal row, class crest ring, demoted external links, remove emoji unmute and favicons. | First fold is one composed scene. No floating panels. |
| 4 | **Shared chrome** | Part 7.7 leather nav + character chip, plinth footer, illustrated empty states (Builds, AH), SVG spec sigil set (27, one consistent line style). | Nav/footer identical on all pages; no orphan Warrior row anywhere. |
| 5 | **Content pages** | Part 6 in order: Builds, Library Books, Macros, Professions, Addons, Auction House, Hunter Hub (as class-hub template). Then ambient particles + opt-in sound. | Every page matches the bible; design-progress.md lists nothing open. |

**Art pipeline (parallel, outside Claude Code):** produce spec backgrounds per Part 8 rules (2560×1440 webp ≤350 KB + 640px mobile crop, darker centre third). Drop them in `/assets/art/specs/<class>-<spec>.webp`; Phase 2's variables pick them up automatically.
