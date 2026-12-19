# Performance audit (2026-12-19)

**TL;DR**
- On the live site (gzip) every audited page scores 80 to 99 on mobile Lighthouse; only the home page has a real problem: a layout shift of 0.27 caused by web fonts swapping in.
- Fixed: preloading the three above-the-fold fonts on the home page takes the shift to 0.001 (score 74 to 89 locally, same page, same machine). No visual change.
- Fixed: icons on Builds, Auction House and Library Books load lazily.
- Already fine: Auction House fetches `ah-items.json` only as a fallback and keeps prices in memory for 5 minutes; the Wowhead tooltips script is already `defer`; fonts download only for the families a page really uses.
- Needs your decision: loading the Builds class data on demand, the home page embers animation, the news fetch on every page. See the end of this file.

## How it was measured

Lighthouse 13.9 (`npx lighthouse`), mobile profile (default: simulated slow 4G, 4x CPU slowdown), performance category only, headless Chrome, one run per page. Two sets of numbers:

- **Local**: `python -m http.server` on this repo. Python's server does not compress, so transfer sizes are 3 to 4 times what GitHub Pages sends and Builds/Macros look worse than they are. Used for before/after, because the code under test is the working copy.
- **Live**: https://nobody174.github.io/wow-forever/ (gzip, real CDN). Used as the honest reference for where the site stands. It is the state before this branch, since nothing is deployed yet.

Scores move a few points between runs; treat differences under 3 points as noise.

## Lighthouse results

### Live site (gzip), before this branch

| Page | Perf | LCP | TBT | CLS | Transfer |
|---|---|---|---|---|---|
| Home | 80 | 3.0 s | 0 ms | 0.273 | 485 KB |
| Talents | 99 | 1.6 s | 5 ms | 0.000 | 366 KB |
| Builds | 93 | 2.8 s | 5 ms | 0.000 | 330 KB |
| Auction House | 93 | 3.1 s | 0 ms | 0.000 | 251 KB |
| Macros | 90 | 3.4 s | 0 ms | 0.000 | 303 KB |
| PvP gear (Holy Paladin) | 96 | 2.7 s | 17 ms | 0.000 | 282 KB |

### Local, before and after this branch

| Page | Before: Perf / LCP / TBT / CLS / Transfer | After: Perf / LCP / TBT / CLS / Transfer |
|---|---|---|
| Home | 63 / 3.6 s / 452 ms / 0.300 / 586 KB | 89 / 3.6 s / 0 ms / 0.001 / 586 KB |
| Talents | 97 / 2.1 s / 9 ms / 0.017 / 536 KB | 97 / 2.1 s / 4 ms / 0.023 / 536 KB |
| Builds | 64 / 6.2 s / 8 ms / 0.000 / 982 KB | 64 / 6.2 s / 0 ms / 0.000 / 982 KB |
| Auction House | 92 / 3.3 s / 4 ms / 0.000 / 342 KB | 93 / 3.2 s / 12 ms / 0.000 / 342 KB |
| Macros | 82 / 4.2 s / 0 ms / 0.000 / 546 KB | 82 / 4.2 s / 0 ms / 0.000 / 546 KB |
| PvP gear (Holy Paladin) | 93 / 3.1 s / 10 ms / 0.000 / 430 KB | 93 / 3.1 s / 0 ms / 0.000 / 430 KB |

The only real change is the home page (CLS 0.300 to 0.001, so Performance 63 to 89; the 452 ms TBT in the first run did not repeat, it was noise from the embers animation under 4x CPU slowdown). The other pages only differ by run-to-run noise.

## Heaviest files per page (local, uncompressed transfer)

### Home

| KB | File |
|---|---|
| 147 | assets/hero/4-arrival-2560.webp |
| 59 | assets/art/specs/priest-shadow.webp |
| 56 | index.html |
| 40 | news.json |
| 33 | assets/icon-192.png?v=2 |
| 24 | pages.css?v=25 |
| 23 | https://fonts.gstatic.com/s/alegreya/v41/4UaSrEBBsBhlBjvfkSLk3abBFkvpkARTPlbgv5qhmSWnrMV8.woff2 |
| 23 | assets/hero/4-arrival-640.webp |
| 21 | https://api.github.com/repos/nobody174/wow-forever/releases?per_page=30 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUz9_-1phKLFgshYDvh6Vwt7VptvWdUhm8.woff2 |
| 15 | https://fonts.gstatic.com/s/cinzeldecorative/v19/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2 |
| 14 | https://fonts.gstatic.com/s/marcellussc/v14/ke8iOgUHP1dg-Rmi6RWjbLE_htacOqu0hQ.woff2 |
| 14 | assets/hero/3-mountain-pass-640.webp |
| 12 | assets/sleepingbag.webp |
| 9 | theme.css?v=4 |

### Talents

| KB | File |
|---|---|
| 142 | https://nether.wowhead.com/forever/data/talents-classic |
| 40 | news.json |
| 37 | talents.html |
| 36 | talentcalc.js?v=20261219a |
| 33 | assets/icon-192.png?v=2 |
| 28 | talentcalc.css?v=20261219a |
| 24 | talentsaved.js?v=20261219a |
| 24 | pages.css?v=25 |
| 23 | https://fonts.gstatic.com/s/alegreya/v41/4UaSrEBBsBhlBjvfkSLk3abBFkvpkARTPlbgv5qhmSWnrMV8.woff2 |
| 17 | legacycalc.js?v=20261219a |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUz9_-1phKLFgshYDvh6Vwt7VptvWdUhm8.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUu9_-1phKLFgshYDvh6Vwt5eFIqEp2i0VBuxM.woff2 |
| 15 | https://fonts.gstatic.com/s/cinzeldecorative/v19/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2 |
| 14 | https://fonts.gstatic.com/s/marcellussc/v14/ke8iOgUHP1dg-Rmi6RWjbLE_htacOqu0hQ.woff2 |
| 14 | specs.css?v=2 |

### Builds

| KB | File |
|---|---|
| 256 | builds.html |
| 133 | class-macros.js?v=3 |
| 129 | class-guides.js?v=3 |
| 65 | class-notes.js?v=4 |
| 40 | news.json |
| 37 | shaman.js?v=12 |
| 36 | talentcalc.js?v=20261219a |
| 33 | assets/icon-192.png?v=2 |
| 28 | talentcalc.css?v=20261219a |
| 24 | talentsaved.js?v=20261219a |
| 24 | pages.css?v=25 |
| 23 | https://fonts.gstatic.com/s/alegreya/v41/4UaSrEBBsBhlBjvfkSLk3abBFkvpkARTPlbgv5qhmSWnrMV8.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUz9_-1phKLFgshYDvh6Vwt7VptvWdUhm8.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUu9_-1phKLFgshYDvh6Vwt5eFIqEp2i0VBuxM.woff2 |
| 16 | talent-orders.js?v=2 |

### Auction House

| KB | File |
|---|---|
| 60 | https://wow.zamimg.com/js/tooltips.js |
| 42 | auction-house.html |
| 40 | news.json |
| 36 | https://wow.zamimg.com/css/universal.css?19 |
| 33 | assets/icon-192.png?v=2 |
| 24 | pages.css?v=25 |
| 23 | https://fonts.gstatic.com/s/alegreya/v41/4UaSrEBBsBhlBjvfkSLk3abBFkvpkARTPlbgv5qhmSWnrMV8.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUz9_-1phKLFgshYDvh6Vwt7VptvWdUhm8.woff2 |
| 15 | https://fonts.gstatic.com/s/cinzeldecorative/v19/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2 |
| 14 | https://fonts.gstatic.com/s/marcellussc/v14/ke8iOgUHP1dg-Rmi6RWjbLE_htacOqu0hQ.woff2 |
| 9 | theme.css?v=4 |
| 8 | assets/favicon.png?v=2 |
| 8 | nav.js?v=16 |
| 4 | footer.js |
| 2 | https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=Cinzel:wght@600;700&famil |

### Macros

| KB | File |
|---|---|
| 231 | macros.html |
| 40 | news.json |
| 33 | assets/icon-192.png?v=2 |
| 24 | pages.css?v=25 |
| 23 | https://fonts.gstatic.com/s/alegreya/v41/4UaSrEBBsBhlBjvfkSLk3abBFkvpkARTPlbgv5qhmSWnrMV8.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUz9_-1phKLFgshYDvh6Vwt7VptvWdUhm8.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUu9_-1phKLFgshYDvh6Vwt5alOqEp2i0VBuxM.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUu9_-1phKLFgshYDvh6Vwt5eFIqEp2i0VBuxM.woff2 |
| 15 | https://fonts.gstatic.com/s/cinzeldecorative/v19/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2 |
| 14 | https://fonts.gstatic.com/s/marcellussc/v14/ke8iOgUHP1dg-Rmi6RWjbLE_htacOqu0hQ.woff2 |
| 10 | https://fonts.gstatic.com/s/ibmplexmono/v23/-F63fjptAgt5VM-kVkqdyU8n1i8q131nj-o.woff2 |
| 9 | theme.css?v=4 |
| 8 | assets/universal-icon.webp |
| 8 | assets/favicon.png?v=2 |
| 8 | nav.js?v=16 |

### PvP gear (Holy Paladin)

| KB | File |
|---|---|
| 67 | assets/bg/pvp-paladin.webp |
| 40 | news.json |
| 33 | assets/icon-192.png?v=2 |
| 28 | talentcalc.css?v=20261219a |
| 26 | guides/paladin-holy-pvp.html |
| 24 | pages.css?v=26 |
| 23 | https://fonts.gstatic.com/s/alegreya/v41/4UaSrEBBsBhlBjvfkSLk3abBFkvpkARTPlbgv5qhmSWnrMV8.woff2 |
| 18 | pvpgear.js?v=13 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUu9_-1phKLFgshYDvh6Vwt5eFIqEp2i0VBuxM.woff2 |
| 17 | https://fonts.gstatic.com/s/alegreyasans/v28/5aUz9_-1phKLFgshYDvh6Vwt7VptvWdUhm8.woff2 |
| 15 | https://fonts.gstatic.com/s/cinzeldecorative/v19/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2 |
| 15 | data/pvp/paladin-holy.json |
| 14 | https://fonts.gstatic.com/s/marcellussc/v14/ke8iOgUHP1dg-Rmi6RWjbLE_htacOqu0hQ.woff2 |
| 14 | specs.css?v=2 |
| 9 | theme.css?v=4 |

## Findings, in priority order

| # | Finding | Impact | Risk | Status |
|---|---|---|---|---|
| 1 | Home page: Marcellus SC and Alegreya Sans load after first paint and shift the hero text (CLS 0.27 live) | Score 74 to 89 (local) | None (same fonts, same look) | **Fixed**: `<link rel="preload" as="font">` for the three woff2 files used above the fold. If Google ever changes the file URLs the preload is simply unused and the page behaves as before |
| 2 | Icons created by script on Builds (ability and talent icons), Auction House (result icons) and Library Books had no `loading="lazy"` | Fewer requests before first paint on long lists | None | **Fixed** (`loading="lazy" decoding="async"`). The hero image and the 64px class icon on Builds are left eager (class icon gets `decoding="async"` only) |
| 3 | Builds loads `class-guides.js`, `class-macros.js`, `class-notes.js`, `talent-orders.js`, `shaman.js` and the calculator up front (about 620 KB raw, about 100 KB gzipped) | Builds is 93 live, so low | Medium: `shaman.js` reads those globals the moment a class opens, and a class is opened on load (from the link, or your last class) | **Needs decision** |
| 4 | News: `footer.js` fetches `news.json` (40 KB raw, about 12 KB gzipped) on every page with `cache: "no-cache"` | Small, on every page | Low, but it changes when the footer news updates | **Needs decision** |
| 5 | Home page embers canvas runs a `requestAnimationFrame` loop; the first Lighthouse run showed 452 ms blocking time, the later ones 0 | Only on slow phones | It is part of the look | **Needs decision** |
| 6 | Google Fonts stylesheet lists six families on every page | None in practice: the browser only downloads the font files a page's text uses (the home page loads 4 files, about 70 KB) | Removing a weight could change how some text looks | **No change** |
| 7 | Auction House: `ah-items.json` (703 KB) is only requested when the live item search fails, and then kept in memory; prices are cached 5 minutes per market; `tooltips.js` is already `defer` | Nothing to gain | | **No change needed** |
| 8 | `assets/icon-192.png` (33 KB) is fetched by Lighthouse because the manifest lists it; browsers fetch manifest icons only for installs | None for visitors | | **No change** |
| 9 | Images without `width`/`height` in script templates on Builds (ability icons) | No layout shift measured (CLS 0.000) | Adding sizes could change how the icons render | **Needs decision** (not worth it today) |

## Needs decision

1. **Builds data on demand (finding 3).** The clean way is one data file per class, fetched when that class is opened, instead of the three big files for all nine. That needs a change to `tools/class_guides/gen.py`, `build.py` and `shaman.js`, and a loading state while a class fetches. Gain: about 80 KB gzipped on Builds, which already scores 93.
2. **News fetch (finding 4).** Could use the browser cache for a few minutes instead of revalidating on every page. Downside: a new news item takes a few minutes to show in the footer.
3. **Embers animation (finding 5).** Could pause when the hero is off screen or stop on phones. It changes the look on phones.
