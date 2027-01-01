# CarColorPhotos — Editorial & Production Guidelines

Saved from the user's standard **「미국용 실차 색상 사이트 — 만들 때 지킬 점」 (`#19132`, 2026-12-28)**.
Every new guide, page or photo on this site must follow this file. The pilot site in this folder already implements all of it.

---

## 1. Brand, required pages and wording

- **Brand name (confirmed 2026-12-28):** `CarColorPhotos` (`CP` mark).
- **Brand/domain candidates must be generic words only.** Never put a trademark word such as `kia` or `hyundai` in a brand name, wordmark or domain.
  - Candidate 1: **KoreanCarColors** — `koreancarcolors.com`
  - Candidate 2: **RealPaintAuto** — `realpaintauto.com`
  - Candidate 3: **ShowroomHues** — `showroomhues.com`
- **Never use Kia or Hyundai logos, official promotional images, or imitate the official website designs.** Text-only model labels ("Kia", "Hyundai") in badges are fine; brand logos and official assets are not.
- **Required pages (all three must exist):**
  1. `About` — `/about` (`about.html`)
  2. `Contact` — `/contact` (`contact.html`) — never publish a real name or personal phone number; use the placeholder contact notice / form with `hello@yourdomain.com`
  3. `Privacy Policy` — `/privacy` (`privacy.html`) — AdSense-ready framework; ads are OFF today
  - Supporting pages: `How We Shoot & Disclaimer` (`/how-we-shoot`), `404` (`404.html`).
- **Required sentence in About and in every footer:**
  > Independent personal site — not affiliated with Kia or Hyundai
- **Model exclusion:** only models sold in the U.S. Never write about U.S.-unsold models: **EV5, K8, Morning (Picanto), Ray, PV5, Bongo, Mohave** (excluded completely).

## 2. Photo rules

- Use **only already-blurred photos** (license plates, faces, reflections, dealer names, phone numbers, stickers, QR/barcodes). **EXIF/GPS must be 0.**
- **Long edge 1200–1600 px, WebP**, quality ~82 (`tools/build_images.py`).
- **`loading="lazy"` on every image except the first hero image** (that one is `eager`).
- **English descriptive file names**: `YYYY-make-model-color-view.webp`
  - e.g. `2027-kia-carnival-snow-white-pearl-front.webp`, `2028-hyundai-santa-fe-abyss-black-pearl-soil-brown-second-row.webp`
- **Specific English `alt`**: model year + make/model + official paint/interior name + view/feature shown (e.g. "2027 Kia Carnival in Snow White Pearl, front three-quarter view on a rainy Korean dealer lot").
- **No Korean text may appear in any published photo.** Do not use the Korean-labelled composite split images from the drafts (`00_compare_*.jpg`). Build new English-labelled exterior/interior splits from clean photos only (`tools/build_images.py`).
- Known unsafe draft photos (visible Korean text) — do not reuse: Carnival `00_compare`, `10_center_console`, `11_surround_view`, `12_cluster`, `19_cargo_rows`, `17_third_row_rear`, `03_side`; Santa Fe `00_compare`, `15_tailgate`, `17_cargo`, `08_interior_front`, `09_driver_view`.
- Always say when and in what weather the photos were taken (outdoors in Korea; rain, snow, overcast).

## 3. Article rules (fresh U.S. copy — never a translation)

1. **Write for U.S. readers from scratch.** Do not translate the Korean Tistory post. Check U.S. facts (MSRP, trims, paint costs, EPA figures, inches/miles/mph) and write new prose around the photos.
2. **Exact line at the very top of every article** (first element in the article body, styled `.korean-spec-line`):
   > Korean-spec showroom photo — U.S. colors and trims may differ.
   - Keep the fuller disclosure too, in the notice box at the top and bottom:
     > Photos show Korean-spec showroom vehicles for real-life color reference. U.S. trims, features, and paint availability may differ.
3. **No Korean price conversions.** Show **U.S. MSRP only**, with source and date checked. Do not print won amounts, exchange rates or Korean prices. Do not use km/L; use **mph, miles, mpg, inches, USD** only.
4. **Title formula:** model year + model + `Colors` or `Real Photos` (e.g. `2027 Kia Carnival Snow White Pearl: Real Photos, Taupe Interior & U.S. Trim Guide`; `2028 Hyundai Santa Fe Facelift First Look: Real Photos of Abyss Black Pearl & Soil Brown (Korean-Spec)`).
5. **First paragraph:** name the model, the color and the shooting time (month/year) immediately.
6. **No guessing unconfirmed U.S. specs.** If Hyundai/Kia has not announced U.S. trims, engines, prices or dates for a facelift, write "has not announced" and attribute outlet expectations (e.g. "Car and Driver and Motor1 expect it as the 2028 model year").
7. **U.S. 2027 Seltos note (updated 2027-01-01):** the **2027 Seltos Hybrid is on sale in the U.S.** — Kia America announced U.S. pricing on **December 3, 2026** (press release 25521), from $28,390 (S FWD). The 2027 U.S. Seltos lineup has three powertrains: **2.0L gasoline, 1.6L turbo and the 1.6L hybrid** (155 hp FWD / 175 hp eAWD). Do not write that the U.S. has no Seltos Hybrid.
8. **No personal/company identifiers:** no real names, dealership names, phone numbers, Kakao/sales prompts, and no links to the Korean Tistory blog (`kiacarstory.tistory.com`).
9. Every guide ends with **Sources & notes** (publisher, document, date checked) and the author box. Checked date in the pilot posts: **December 28, 2026**.
10. Every guide keeps: **photo-first minimal-text layout (updated 2026-12-30 per user `#23227`, matching AutoSilcha `#244` gold standard)**:
   - **Exact section order:**
     1. Top `.korean-spec-line` + concise H1 + 1–2 sentence intro + **hero split photo immediately**
     2. **4-row Quick Summary table** (`Vehicle & Color` / `Starting U.S. MSRP` / `EPA MPG` / `Shot Conditions`) — **NO duplicated numbers** in paragraphs below!
     3. **Real Exterior & Interior Photos FIRST** (before trim/MSRP/spec/competitor tables!) with crisp 1-line captions
     4. Trim/MSRP, color, Korean-spec vs U.S. & competitor tables (**each number appears ONCE**)
     5. Short `Good Fit / Skip If` 2-box summary (green/amber)
     6. Concise FAQ accordion (`FAQPage` JSON-LD, 3–5 short Q&As)
     7. Sources & notes + author box
   - **Prose minimization & zero duplication:** keep every paragraph 1–2 short sentences, cut long essay-style text, replace repeated narrative descriptions with bullets or photos, and remove duplicate Korean-spec callout boxes when the top banner already states it.

## 4. URL structure

Clean, extensionless URLs (Cloudflare Workers `404-page` handling + `/foo` → `foo.html`).

| Page type | URL | Status |
|---|---|---|
| Guide post | `/guides/<descriptive-slug>` | live in pilot |
| **Model hub** (create when 3+ posts exist for that model) | `/<make>-<model>-colors/` e.g. `/kia-carnival-colors/`, `/hyundai-santa-fe-colors/`, `/kia-sportage-colors/`, `/kia-seltos-colors/`, `/kia-sorento-colors/` | to create later |
| Comparison post (A vs B) | `/guides/<make>-<model>-<color-a>-vs-<color-b>` | reserved |
| Core pages | `/about`, `/contact`, `/privacy`, `/how-we-shoot` | live in pilot |

- Hub pages are generated only once **three or more guide posts** exist for that model; each hub links to its posts and each post links back to its hub.
- Every URL must appear in `sitemap.xml` and match its canonical URL.
- `SITE_URL` (live since 2026-12-28, no custom domain): `https://carcolorphotos.jdo0305.workers.dev` — replace everywhere only if a real domain is connected later.

## 5. Verified U.S. facts snapshot (checked 2026-12-28) — for the next guides

- **2027 Kia Carnival (U.S.)** — 8 exterior colors: Snow White Pearl +$495 (all trims), Ceramic Silver +$495 (all), Aurora Black Pearl +$495 (SX, SX Prestige), Astra Blue +$495 (SX, SX Prestige), Panthera Metal (LX–EX), Deep Chroma Blue (LX–EX), Ivory Silver (EX–SX Prestige), Iceberg Green (EX–SX Prestige, new for 2027). Interiors: Off-Black & Taupe two-tone (LX cloth; LXS–SX SynTex), Off-Black (EX–SX Prestige), Deep Navy & Misty Gray (SX, SX Prestige), Off-Black & Tuscan Umber (SX, SX Prestige). MSRP: LX $37,490 → SX Prestige $51,590; HEV LXS $41,490 → HEV SX Prestige $53,590; destination $1,545. EPA hybrid 34/32/33 mpg; V6 18/26/21.
- **2027 Kia Sportage Hybrid (U.S.)** — 7 exterior colors: Gravity Gray, Fusion Black, Snow White Pearl (+$495), Wolf Gray (+$495, S up), Heritage Blue (S up), Vesta Blue (S, EX only), Shadow Matte Gray (+$595, X-Line & SX Prestige only). Interiors: Saturn Black, Saturn Black & Misty Gray, Terracotta Brown (X-Line), Carmine Red (SX Prestige). Hybrid LX starts $30,590.
- **2027 Kia Seltos (U.S., updated 2027-01-01)** — three powertrains: **2.0L gasoline (147 hp, IVT), 1.6L turbo (190 hp, 8-speed automatic) and the new 2027 Seltos Hybrid** (press release 25521, 2026-12-03: S FWD $28,390 → X-Line SX eAWD $33,790; 155 hp FWD 46/39/43 mpg, 175 hp eAWD 42/37/40 mpg). 12 exterior colors: Aurora Black Pearl, Interstellar Gray, Snow White Pearl (+$445), Pale Gray (+$445), Ivory Silver (LX, S, EX, Hybrid S, Hybrid EX), Frost Blue, Iceberg Green, Terrain Brown (X-Line only), Magma Red Matte (X-Line only, +$545), plus 3 two-tone black-roof choices (Snow White / Frost Blue / Terrain Brown, X-Line S only). LX starts $24,990; destination $1,495.
- **2027 Kia Sorento Hybrid (U.S.)** — 7 exterior colors: Interstellar Gray, Pale Gray (+$495), Snow White Pearl (+$495), Aurora Black Pearl, Mineral Blue, Cityscape Green, Volcanic Sand. U.S. hybrid interior is Black/Gray (Korean Olive Brown is not on the U.S. hybrid list). EX starts $39,090.
- **2027 Hyundai Santa Fe (U.S., pre-facelift)** — 9 exterior colors: Serenity White (+$500), Phantom Black, Shimmering Silver, Hampton Gray, Ecotronic Gray, Atlantis Blue (SEL up), Ultimate Red (+$500, SEL up), Earthy Brass Matte (+$1,000, XRT/Limited/Calligraphy), Ecotronic Gray Matte (+$1,000, XRT/Limited/Calligraphy). Interiors: Black, Gray, Pecan Brown (Limited/Calligraphy, paint-dependent). MSRP: SE $35,400; SEL $37,940; XRT $42,390 (AWD); Limited $44,950; Calligraphy $47,950; Hybrid SE $36,750 → Calligraphy Hybrid $49,050 (FWD); AWD +$1,800; freight $1,650. 2.5L turbo 277 hp; hybrid 231 hp (37/36/36 mpg FWD).
- **2028 Hyundai Santa Fe facelift (Korean-spec, "2027 Santa Fe" in Korea)** — revealed Dec 9, 2026; U.S. pricing/dates not announced (U.S. outlets expect 2028 MY). Korean colors: Creamy White Pearl, Abyss Black Pearl (A2B), Quantum Silver Pearl, Ecotronic Gray Pearl, Mudstone Gray Metallic, Agave Green Metallic, Baja Sand, Creamy White Matte, Ecotronic Gray Matte. Korean interiors: Black, Black & Soil Brown, Black & Agave Green. U.S. 2027 black is Phantom Black (S3B), not Abyss Black Pearl. Santa Fe EREV confirmed for H1 2027 (Alabama, >600 miles target).
- Exchange rates and Korean prices are **not** used on the site.

## 6. Pre-launch checklist (not done in pilot)

1. ~~Confirm brand name → replace wordmark, `CP` mark and the placeholder `SITE_URL`~~ — done 2026-12-28 (`CarColorPhotos`).
2. ~~Create GitHub repo (public) → push → Cloudflare Workers (free) using `wrangler.jsonc`; verify `/.git/config` is 404 and `preview-*.png` / `tools/` are not served (`.assetsignore`)~~ — done 2026-12-28 (`jdo0305-cyber/carcolorphotos`).
3. Google Search Console + Bing Webmaster Tools → submit `/sitemap.xml` (not yet).
4. AdSense: add site to the existing account, `ads.txt`, W-8BEN; update `privacy.html` when ads go live.
5. Replace `hello@yourdomain.com` with the real domain mailbox on `contact.html`, `about.html`, `how-we-shoot.html`, `privacy.html`.
