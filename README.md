# CarColorPhotos — static site (live on Cloudflare Workers, free workers.dev)

An English-language, U.S.-facing reference for **real photos of Korean-spec Kia and Hyundai paint colors and interiors**, mapped to U.S. trims, MSRP, paint costs and availability.

> **Status:** live at **https://carcolorphotos.jdo0305.workers.dev** — GitHub `jdo0305-cyber/carcolorphotos` (public) → Cloudflare Workers Builds (static assets, no custom domain).
> No AdSense / GSC / Bing yet. Local folder keeps its original name `real-car-colors-pilot/`.
> Reading rules: **`GUIDELINES.md`** (the user's `#19132` standard, saved in full).

## Live deployment (2026-12-28)

- **URL:** https://carcolorphotos.jdo0305.workers.dev (free `*.workers.dev` subdomain; no custom domain, no payment)
- **Repo:** https://github.com/jdo0305-cyber/carcolorphotos (public, `main`)
- **Cloudflare:** Workers & Pages → Worker `carcolorphotos` (static assets only) ← Workers Builds connected to the GitHub repo. Deploy command `npx wrangler deploy`, build command none, root `/`. Every push to `main` auto-deploys.
- **First build:** `#a83bc3fe` (commit `d7e3380`, 2026-12-28 14:52 KST). A build created `.wrangler/tmp/*.pid` in the repo root, so `.assetsignore` now also lists `.wrangler` and `.wrangler/**`; commit `54a0899` removed it (worker version `a772998b`, Ready).
- **Verified live:** all pages 200 (clean URLs; `/about.html` etc. 307 → `/about`), 21 WebP 200, `/.git/config` `/.git/HEAD` `/wrangler.jsonc` `/.assetsignore` `/README.md` `/GUIDELINES.md` `/tools/*` `/preview-*.png` `/.wrangler/*` → 404, desktop 1280 + mobile 390 console errors 0 · overflow 0 · Korean text 0.

## Folder layout

```
real-car-colors-pilot/
  index.html                 Home: hero, brand filter (All / Kia / Hyundai), 2 guide cards,
                             trust strip, Comparisons placeholder, Model Color Guides, How We Shoot
  about.html                 About CarColorPhotos
  contact.html               Contact (placeholder mailbox hello@yourdomain.com, mailto form)
  how-we-shoot.html          How We Shoot & Disclaimer (incl. Korean-spec disclosure)
  privacy.html               Privacy Policy (AdSense-ready framework: ads are OFF today)
  404.html                   404 page (Cloudflare "404-page" handling)
  guides/
    2027-kia-carnival-snow-white-pearl-real-photos-taupe-interior.html
    2028-hyundai-santa-fe-facelift-abyss-black-pearl-soil-brown.html
  assets/photos/             10 WebP photos per guide (English file names, 1200-1600 px, EXIF 0)
  styles.css                 Shared styles (light editorial magazine tone)
  app.js                     Mobile nav, brand filter, reading progress, TOC highlight, mailto form, year
  favicon.svg
  robots.txt                 Allow all + Sitemap URL
  sitemap.xml                7 URLs (home, 2 guides, about, how-we-shoot, contact, privacy)
  wrangler.jsonc             Cloudflare Workers static assets config (same shape as OKL)
  .assetsignore              Blocks .git, wrangler.jsonc, README, GUIDELINES, tools/ and preview screenshots
  GUIDELINES.md              Full editorial & production rules (#19132) + URL/hub structure + U.S. facts snapshot
  tools/build_images.py      Rebuilds assets/photos (WebP + English-labelled split heroes) from the blurred drafts
  tools/qa_capture.py        Playwright QA + the three preview screenshots (needs Playwright chromium)
  preview-home-desktop.png   QA screenshot (1280px) — not deployed
  preview-home-mobile.png    QA screenshot (390px) — not deployed
  preview-post-carnival.png  QA screenshot (1280px) — not deployed
```

## SITE_URL

Every canonical / OG / JSON-LD / sitemap / robots URL uses:

```
https://carcolorphotos.jdo0305.workers.dev
```

If a real domain is connected later, replace that base URL everywhere (HTML, `robots.txt`, `sitemap.xml`) and the `name` in `wrangler.jsonc` stays `carcolorphotos`. The wordmark is `CarColorPhotos`, the mark is `CP`, and the mailbox `hello@yourdomain.com` is still a placeholder.

## Photo sources (already blurred + EXIF-free)

- Carnival: `downloads/tistory-draft-2026-12-28/images/` — 2027 Kia Carnival Hybrid 9-seater Noble, Snow White Pearl (SWP), Taupe interior, rainy outdoor dealer lot.
  - Not used (Korean text visible in the draft): `00_compare_carnival_ext_int.jpg`, `10_center_console.jpg`, `11_surround_view.jpg`, `12_cluster.jpg`, `19_cargo_rows.jpg`, `17_third_row_rear.jpg`, `03_side.jpg`.
  - New English-labelled split hero built from `02_front34.jpg` + `09_interior_front.jpg`.
- Santa Fe: `downloads/tistory-draft-santafe-pe-2026-12-28/images/` — Korean-spec 2027/2028 Hyundai Santa Fe facelift Calligraphy Hybrid 5-seater, Abyss Black Pearl (A2B), Black & Soil Brown interior, snowy outdoor dealer lot.
  - Not used (Korean text visible in the draft): `00_compare_santafe_ext_int.jpg`, `15_tailgate.jpg`, `17_cargo.jpg`, `08_interior_front.jpg`, `09_driver_view.jpg`, `11_driver_seat.jpg`, `13_door_trim.jpg`.
  - New English-labelled split hero built from `03_front34_right.jpg` + `10_dashboard.jpg`.

All outputs are WebP (long edge 1200–1600 px, quality 82, EXIF/GPS stripped) with descriptive English file names such as `2027-kia-carnival-snow-white-pearl-front.webp`. Regenerate with:

```bash
python3 tools/build_images.py
```

## QA

```bash
PLAYWRIGHT_BROWSERS_PATH=/workspace/playwright-cache \
LD_LIBRARY_PATH=/workspace/scratch/libs/usr/lib/x86_64-linux-gnu \
python3 tools/qa_capture.py
```

Checks every page at 1280px and 390px: HTTP 200, console errors 0, failed requests 0, broken images 0 after lazy-load scroll, horizontal overflow 0, Korean characters in rendered text 0, brand filter, TOC anchors, mobile nav, internal links. Saves the three `preview-*.png` files.

## Launch checklist

1. ~~Confirm brand name → replace wordmark, `CP` mark and `SITE_URL`~~ — done 2026-12-28 (`CarColorPhotos`, `https://carcolorphotos.jdo0305.workers.dev`). Placeholder mailbox `hello@yourdomain.com` is still pending.
2. ~~Create GitHub repo (public) and push; connect Cloudflare Workers (free) using `wrangler.jsonc`~~ — done 2026-12-28 (`jdo0305-cyber/carcolorphotos`).
3. ~~Verify `/.git/config` returns 404 and that `preview-*.png`, `tools/` and `GUIDELINES.md` are not served (`.assetsignore`)~~ — done 2026-12-28 on live.
4. Add to Google Search Console + Bing Webmaster Tools and submit `/sitemap.xml` (not yet).
5. AdSense: add the site to the existing account, add `ads.txt` (and W-8BEN if not done), turn on ads only after review; update `privacy.html` once ads are live.
6. When 3+ guides exist for a model, create its hub page at `/<make>-<model>-colors/` (see `GUIDELINES.md` §4).
