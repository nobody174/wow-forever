# Assets, icons, manifest

Images, link previews, installable-app meta. Moved out of CLAUDE.md 2026-10-16.

- `assets/hero/<name>-{2560,1280,640}.webp` — landing page paintings, exported from `assets/hero-src/` (Gemini, 1376x768,
  see its README; 1 and 2 have 3% cropped from each edge; 2560 is upscaled). `index.html` rotates them every 2 days
  (UTC day / 2); `?bg=1..4` previews one.
- `assets/sleepingbag.webp` — small icon (256×256) for the Cozy Sleeping Bag overlay
  plaque on `index.html`. Generated via local ComfyUI (SDXL base txt2img), finalized
  with Pillow (resize, exported as WebP).
- `assets/universal-icon.webp` — roster icon for the "Universal" tab on `macros.html`
  (dwarf+bear emblem, self-hosted from wow4ever.quest's own logo, converted to WebP).
  Class roster icons (Priest/Shaman/Paladin/Warlock/Hunter/Warrior/Rogue/Mage) are
  NOT local assets — they're hotlinked from Wowhead's icon CDN (`wow.zamimg.com`)
  directly in `template.html`'s `CLASS_ICONS` map.

- Chat apps cache link previews: bump `og.jpg?v=` on every page after changing the picture.
- `assets/og.jpg` (1200×630 link-preview image: `hero-src/4-arrival.jpg` with "Road to Forever" in Cinzel Decorative on the dark
  right side, rendered with headless Chrome), `assets/favicon.png` + `assets/icon-180.png` (the road-to-infinity logo, from `addon/art/export_site_icons.py`; bump their `?v=` after a change). Every
  page's `<head>` has description, `og:*`/`twitter:card` tags and the icons — new pages
  need the same block (macros.html gets it from template.html).
- `manifest.webmanifest` + the `manifest` / `apple-mobile-web-app-*` tags in every page's `<head>` (2026-10-12): makes the site an installable
  standalone app (iPhone: Safari > Share > Add to Home Screen; Edge on iOS may still open a normal tab). `assets/icon-192.png` / `icon-512.png`
  come from the same script and `addon/art/logo.svg`. New pages need the same four meta lines.
- `assets/drafts/` — gitignored scratch folder for image-generation drafts/
  intermediates (hero and icon art both land here). Not part of the deployed site.

## Provenance strip
`provenance.js` fills `<div id="provenance"></div>` on Builds and Macros (`template.html`)
with "Client, updated date, beta data" from `data-version.json`. `build.py` writes that file: `CLIENT_VERSION` / `DATA_STATE` are the
two constants to edit when the release client number is known; the date is the day the content last changed: a hash of `CONTENT_FILES` is stored as `content`, and `python build.py --check-data-version` (CI) fails when it is stale. A new page gets the strip by adding the div and `<script src="provenance.js" defer></script>`.

`assets/links/*.png`: favicons of the sites under Fellow travellers on the home page (48px copies, fetched once). Their marks belong to those sites; they are used only beside the link to them.
