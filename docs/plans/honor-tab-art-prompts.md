# Honor tab art prompts (Gemini)

Part of [honor-tab-plan.md](honor-tab-plan.md). Written 2026-12-21. Not shipped; the art is optional and waits until the
layout is settled ([honor-tab-mock.html](honor-tab-mock.html)).

Needed: 14 rank insignia (our own designs, one family, growing from Rank 1 to Rank 14) and 4 battleground sigils
(Alterac Valley, Warsong Gulch, Arathi Basin, Darkspear Islands). Everything must be original: no Blizzard art or
lookalikes (project rule: our own drawings).

## How to use these

- Gemini cannot reliably give a transparent background, so every prompt asks for flat magenta (`#FF00FF`). We key it out
  afterwards.
- Image models do not draw grids consistently. Make the style anchor first (Prompt B), then the other ranks in rows of
  3 to 5, attaching the anchor image each time. Redo one icon alone if it drifts.
- Keep 2 or 3 spare versions of each icon.
- Shrink the results to 24 px before accepting them: ranks 2 to 5 must stay distinguishable, and the sigils must stay
  recognisable.

## Prompt A: shared style block (paste at the top of every prompt)

```
STYLE (keep identical across the whole set):
A hand-engraved fantasy game icon in a dark medieval "codex" style, like metalwork on an old war-chest.
Material: aged bronze and antique gold with a soft worn patina, thin dark-brown engraved outlines, subtle
brushed-metal grain, gentle top-left light, a soft inner shadow. Colours only from this palette:
  bronze #8C6A3C, dark bronze #5C4527, gold #C9A45C, bright gold #E8C77A,
  stone black #0F0E0D / #23201C, vellum highlight #E9DFC7 (tiny accents only).
No other hues. No gradients to blue or purple. No glow, no lens flare, no sparkles, no drop shadow outside the shape.
Bold, simple, readable silhouette: it must still be recognisable shrunk to 24 pixels, so thick outlines and few
large shapes, no fine detail, no tiny text, no letters, no numbers.
Original design only. Do not copy or imitate any Blizzard / World of Warcraft insignia, logo or icon.
Flat solid magenta background #FF00FF, nothing else in the background, no border, no frame around the image.
Square, centred, 1024 x 1024, with a clear margin of about 8% on every side.
```

## Prompt B: the style anchor (Rank 1 and Rank 14 together)

```
[paste the STYLE block]

Make two icons side by side on the magenta background, same size, to set the style of a 14-step rank series.

LEFT: RANK 1, the humblest. A round medallion: a plain narrow bronze rim, a dark stone-black centre disc,
and one single small gold chevron (a "V" stripe) in the middle. Plain, modest, almost no ornament.

RIGHT: RANK 14, the grandest. The same round medallion shape and the same rim idea, but now a broad ornate
gold rim with small notches around it, a dark stone-black centre disc, and a large crowned winged
helm or crowned laurel emblem in bright gold in the middle. Radiating small wings or rays out of the rim.
Grand, but still a clean bold silhouette.

They must clearly look like the first and last of one family.
```

## Prompt C: the rank ladder, ranks 2 to 13 (attach the anchor image as a reference; do one row at a time)

```
[paste the STYLE block]

Using the attached image as the style reference, draw the round rank medallions listed below, in a row
on the magenta background, evenly spaced, identical size, identical medallion base (round rim + dark centre disc).
Only the rim richness and the central emblem change, growing steadily more impressive with each rank.
Keep the exact same style, palette and line weight as the reference.

Row 1 (the soldier ranks):
 2: two stacked gold chevrons.
 3: three stacked gold chevrons.
 4: three chevrons with a small rocker (a curved bar) beneath.
 5: three chevrons with a rocker beneath and a small star above.
Row 2 (the knight ranks, rim gets a thin second ring):
 6: a plain gold sword pointing up.
 7: a sword pointing up with a small shield behind it.
 8: a sword and shield with a small crown-like crest above.
 9: a sword and shield framed by two laurel branches.
Row 3 (the commander ranks, rim gets small notches):
 10: a gold winged helm, plain.
 11: a winged helm above crossed swords.
 12: a winged helm above crossed swords, framed by laurel.
 13: a crowned winged helm above crossed swords, laurel and a small star on each side.
```

Rank 14 comes from Prompt B. To get it alone, run B again with only the RIGHT icon.

## Prompt D: battleground sigils (square plaques, one family)

Plaques, not medallions, so they cannot be mistaken for ranks.

```
[paste the STYLE block, but change "Square, centred, 1024 x 1024" to: "Four icons in a 2 x 2 grid"]

Using the same style, draw four small square plaques in a 2x2 grid on the magenta background, identical size,
each a bronze square plaque with slightly rounded corners (about 2% radius), a thin gold inner rule, and a
dark stone-black field in the middle. Each shows ONE bold gold emblem for a battleground. The four must look
like one family.

TOP-LEFT: "Alterac Valley": a snow-capped mountain peak with a small stone watchtower at its foot and a banner
on the tower.
TOP-RIGHT: "Warsong Gulch": a tall banner flag on a pole, fluttering to the right, planted between two sharp
rock walls of a narrow gulch.
BOTTOM-LEFT: "Arathi Basin": an anvil with a hammer resting on it and a small banner planted behind it.
BOTTOM-RIGHT: "Darkspear Islands": a small tropical island with two palm trees, with a curved tusk or
tribal totem pole in front.

No text, no letters, no faction logos. Faction-neutral.
```

## When the images come back

Deliver the PNGs as they are. Claude then keys out the magenta, trims, builds the 4x4 rank sheet (14 cells of 64x64,
256x256 in all) and the 4 sigil cells (48x48), checks them at 24 and 48 px, and runs them through the art pipeline
(`addon/art/slices_to_tga.py`, written through `tga_rle.py`). Rank names come from the game per faction (Alliance
Private to Grand Marshal, Horde Scout to High Warlord); the insignia are faction-neutral on purpose.

Other art ideas (honor and rank point glyphs, bar textures, a rank-up banner frame) are in the plan and are only
worth asking for once the layout is final.
