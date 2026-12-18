# PvP background prompts

Use for any image generator (ComfyUI, Midjourney, etc.). Output 2560x1080 (21:9), also crop-safe for 16:9. Export WebP at about 200 KB.

**Base style (prepend to every prompt):**
`dark fantasy battleground concept art, painterly, moody lighting, wide cinematic composition, empty centre-left area left calm for text overlay, strong vignette, desaturated with one accent colour, no text, no logos, no characters' faces, no watermark, original design (not copied from any game)`

**Negative prompt:**
`text, letters, logo, watermark, UI, faces, close-up portrait, bright cheerful colours, photo, modern objects`

**Generic PvP default (`pvp-default.webp`):**
`crossed banners and a torn war standard on a muddy battlefield at dusk, distant armies as silhouettes, embers in the air, steel-grey and blood-red accents`

**Per class (`pvp-<class>.webp`):**

| Class | Prompt addition | Accent |
|---|---|---|
| Shaman | storm clouds splitting over a battlefield, lightning striking a totem pole, spirit-wolf silhouette, floating stones | electric blue `#0070DE` |
| Warrior | planted greatsword and shattered shields in a trench, war drums, dust | tan `#C79C6E` with blood red |
| Paladin | broken cathedral light shaft over a battlefield, a raised warhammer silhouette, golden dust | warm gold `#F58CBA` pink-gold |
| Hunter | ridge overlooking a battlefield, bow and tracks in the mud, a hawk silhouette in the sky | green `#ABD473` |
| Rogue | rooftops of a besieged city at night, daggers stuck in a wall, smoke and shadows | yellow `#FFF569` |
| Priest | holy light and fallen banners, candle shrine amid ruins, white mist | white `#FFFFFF` and pale gold |
| Mage | arcane portal ripping open over a battlefield, floating runes, frost and fire shards | cyan `#69CCF0` |
| Warlock | demonic rift with green fire, chains and sigils on cracked ground | purple `#9482C9` and fel green |
| Druid | thorn-wrapped war camp in a forest clearing, antlered totem, moonlight | orange `#FF7D0A` |

**Prompt template:** `<base style>, <class addition>, accent colour <accent>`

**After generating:** overlay a `#0F0E0D` gradient (about 75% opacity, darker at the bottom) in CSS so cards stay readable; do not bake the gradient into the image.
