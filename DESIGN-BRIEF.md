# Design brief: Road to Forever (WoW Forever site)

Copy this file to the site repo as DESIGN-BRIEF.md. Edit it whenever the direction changes.

## What the site is
A private-ish site for a small WoW Forever group: macros, builds, addons, launch plan, talent and legacy calculators, professions, auction house prices, library books checklist. Visitors are the group, mostly on desktop, sometimes on phone.

## Visual direction (the goal)
- Dark fantasy. An ancient tome / living codex feel.
- Inspired by WoW, Diablo IV and Hearthstone.
- It must NOT look like a generic SaaS or dashboard template.
- Each class spec has its own identity: a unique title, a legendary symbol, a colour and an environment (for example Shadow is "The Everwatching Void", Fire is "The Worldforge").
- The talent calculator uses tall, unique fantasy artwork per spec as background. Check that text and controls stay readable on top of it.

## Intentional, never report these as defects
- The homepage Unmute button (plays a rock song). It is a deliberate inside joke.
- The pink square on the homepage (plays a meme sound). It is a deliberate inside joke.
- You do not need to press either one. Only confirm they still exist and are visible.

## What good looks like
- Same visual language on every page: header, fonts, colours, buttons, spacing.
- Readable text everywhere, including over artwork.
- Works at 390px wide without horizontal scrolling or clipped content.
- Controls show clear hover, selected and disabled states.
- No leftover placeholder text, no broken images, no console errors.

## Out of scope for this review
- Whether game data (talents, items, prices) is correct.
- Audio quality or loudness.

## Must-check coverage (the reviewer MUST visit every item, at desktop AND phone width)
Pages (verify against the real navigation and add anything missing, including pages not in the top bar):
- Home
- Macros (check the code boxes: no cut-off commands, no ugly default scrollbars)
- Builds
- Addons (check that the version numbers agree with Home)
- Talent / Legacy Calc (check every spec tab, selected and unselected, over its artwork)
- Professions: open EVERY tab, including Enchanting costs, Leatherworking costs and BiS enchants (check that no prices are cut off)
- Auction House
- Library Books
- Hunter Hub
- News
Controls to try on each page: every tab, class picker, spec picker and filter. Check that class pickers on phone are tappable (about 44px) and labeled.

## Coverage rule
If the reviewer could not open or check any item above, the verdict is INCOMPLETE, not PASS. List every unchecked item under "Could not check".
