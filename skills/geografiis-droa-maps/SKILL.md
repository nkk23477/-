---
name: geografiis-droa-maps
description: Make data maps (Europe + Caucasus, or the whole world) for the Facebook page გეოგრაფიის დროა in its dark "night map" style (Dachi The Lynx font, page logo top-right, 1080×1350). Use for any რუკა / map post comparing countries or capitals (snow, daylight, temperature, time zones, etc.).
---

# გეოგრაფიის დროა — map posts (Europe + Caucasus)

Everything needed is inside this skill folder:

| File | What |
|---|---|
| `assets/DachiTheLynx-Regular.otf` | The ONLY font. Family `Dachi The Lynx`, one weight (Regular). Covers Georgian, Latin, digits, punctuation. Never fake bold, never fall back to another font. |
| `assets/logo.png` | Page logo (transparent, 831×1065). Always top-right. |
| `assets/europe.geojson` | Natural Earth 50m countries trimmed to Europe/Caucasus/N. Africa/Middle East; `properties.iso` = ISO A3 (Kosovo = `XKX`). |
| `scripts/mapkit.py` | Projection, frame fit, land paths, font CSS, logo, title, frame, PNG render. |
| `scripts/render.js` | Headless Chromium (preinstalled Playwright) SVG → PNG. |
| `examples/snow_capitals.py` | Approved post 1: "რომელ დედაქალაქებში მოთოვა უკვე?" (icy blue, snowflake markers + dates). |
| `assets/world.geojson` | Whole world (no Antarctica), same `iso`/`name` properties — for world maps. |
| `examples/hot_now_world.py` + `examples/fetch_temperatures.py` | Approved post 3: "სად ცხელა ახლა?" — world map (Equal Earth), live temperature field from Open-Meteo, top‑8 hottest capitals list, Tbilisi + coldest capital callouts, Tbilisi-time stamp. Run fetch first: `python3 examples/fetch_temperatures.py out/ && python3 examples/hot_now_world.py out/`. |
| `examples/daylight_dec21.py` | Approved post 2: "რამდენ საათს ანათებს მზე 21 დეკემბერს?" (latitude bands indigo→gold, isolines, polar-night arc). |

Run an example: `python3 examples/snow_capitals.py <output_dir>` → writes `*_editable.svg` and `*_final.png` (2160×2700). Start every new map by copying the closer example and changing data, colours and labels.

## 1. Fixed look (identical on every map)
- Canvas **1080×1350** (4:5). Export PNG at scale 2 (2160×2700).
- Projection: Lambert azimuthal equal-area centred 18°E 53°N, fitted so Lisbon is at the left and Baku at the right. Iceland, Scandinavia, Turkey and the whole Caucasus are always visible. **Always include the Caucasus (Georgia, Armenia, Azerbaijan).**
- Dark night background (deep navy/indigo vertical gradient + a soft radial glow), tiny star/snow dots, faint graticule. Dark fade bands under the title (top ~300 px) and legend (bottom ~230 px).
- Title: **two lines**, top-left at x=60, baselines 108 / 174, 50 px. Line 1 white, line 2 the theme accent (snow `#8fd6ff`, sun `#ffd36b`). Each line ≤ ~760 px so it never touches the logo. Use `title()` from mapkit.
- Logo: `logo_image()` → top-right, 190 px tall, 34 px from the right, 28 px from the top.
- **No subtitle and no source line on the image** (Nodari removed them). Sources go in the chat reply / caption.
- Legend bottom-left (y ≈ H-150): marker examples or a gradient bar + short Georgian labels.
- Thin frame `frame_border()` at 9 px inset.
- Labels: white names with a dark stroke halo (`paint-order="stroke"`), values in the accent colour. Highlight Tbilisi (bigger marker/text) when it makes sense — it is a Georgian page.
- Colour theme changes per topic (icy blue for snow, indigo→orange→gold for sunlight). Layout, font, logo, frame never change.

### World maps
Equal Earth projection, map full width (≈1050 px) at y≈262–720, Antarctica dropped. The space below the map holds a ranked list (2 columns × 4, number bubbles matching numbered markers on the map with leader lines) and the legend. Live data ("ახლა") must carry a timestamp in Tbilisi time in the legend corner.

## 2. Data rules
- Live weather: Open-Meteo `current=temperature_2m` (free, no key, model-based nowcast, 15‑min steps) — say it is model data, give the time. One capital per country (drop Yangon→Naypyidaw, Abidjan→Yamoussoukro, extra SA capitals).
- Prefer data that can be **calculated** (day length, time zones, distances, sunrise times) — zero risk. Say in the reply that it is Claude's calculation and how (e.g. sunrise→sunset with −0.833° refraction, solar declination −23.44° on 21 Dec).
- For **event data** (snow, temperatures, records) research with web search per city in parallel, keep only reports dated in the current season, and split cities into *confirmed* vs *not confirmed*. The legend must say "ჯერ არ მოუთოვია / არ დასტურდება" style wording — never claim "no snow" without proof. List all sources (markdown links) in the reply and flag the weakest ones.
- Nodari's own eyewitness reports count (e.g. "I'm standing on snow in Tbilisi"). **Ask or check the exact date — don't assume today.** (Lesson: Tbilisi snow was Monday 7 Dec, not the day he wrote.)
- Date format on maps: `7 დეკ.`, `24 ნოე.`, `10 ოქტ.`; times as `9:09`; hours as `5 სთ`.

## 3. Build + check loop
1. Copy an example, edit data/labels/colours.
2. Render at scale 1 and **look at the PNG yourself**. Check: title clear of logo; no label overlaps (dense spots: Benelux, Stockholm/Tallinn/Helsinki, Vilnius/Minsk, Vienna/Prague/Budapest, Belgrade/Zagreb/Sarajevo/Sofia/Skopje, Tbilisi/Yerevan/Baku, Lisbon/Madrid); nothing cut at the edges (Reykjavik, Lisbon, Baku labels); legend not colliding with Nicosia/Athens.
3. Fix by moving labels (`dx, dy, anchor` per city) or dropping minor labels to a plain dot — never by moving a city's real position.
4. Render final at scale 2.

## 4. Deliverables (always)
- `<topic>_final.png` (send with display: render)
- `<topic>_editable.svg` (attach) — font and logo are embedded as base64 and use `xlink:href`, so it opens correctly in Inkscape even without the font installed.
- Save into the repo folder `<topic>-map/` (plus the script as `make_map.py`) and commit/push if working in a git repo.

## 5. Reply to Nodari
Georgian (or the language he wrote in), short: what the map shows, the key numbers for the caption (extremes, Tbilisi vs others), which numbers are calculated vs from news, weak sources, file paths.

## 6. Ideas already proposed (pick next from here)
1. ყველაზე ცივი დედაქალაქები ერთ დღეს (temperature) · 2. ✅ მზის საათები 21 დეკემბერს · 3. თეთრი შობის ალბათობა · 4. საქართველოს სათხილამურო კურორტები · 5. ვინ ხვდება ახალ წელს პირველი (time zones) · 6. თოვლის ბაბუას სახელები · 7. საახალწლო კერძები · 8. ქართველი ემიგრანტები ქვეყნების მიხედვით · 9. დედაქალაქების სიმაღლე ზღვის დონიდან · 10. მეზობლების შედარება. Already done: ✅ first snow in capitals (Dec 2026), ✅ სად ცხელა ახლა (world, 12 Dec 2026).
