# NYNJ Climbing Gym Guide

Compare climbing gyms in NYC and North Jersey: day passes, memberships, student deals and community nights.
Prices are as listed by each gym. No ads, no affiliate links.

Live site: https://chudy-rolling.github.io/nynj-climbing-gym-guide/

## How the site is built
1. `source/design/*.dc.html` are the confirmed designs, copied from the Claude Design canvas.
2. `python3 source/prepare.py source/design source/src` adds the site hooks (phone layout classes, language switch, likes).
3. `python3 source/build.py source/src .` writes `index.html`, `calendar.html` and `contact.html` (and the `zh/` copies).

`source/dc-lite.js` renders the pages, `source/i18n.js` holds the Chinese translations, `source/site.css` holds the
phone layout, `source/analytics.js` counts visits with GoatCounter and `source/likes.js` handles the like button.

## Chinese pages, search engines and AI assistants
The build writes every page twice: English at the root and Chinese under `zh/` (old `?lang=zh` links redirect there).
`source/seo.py` adds what crawlers need, because most AI crawlers don't run JavaScript:
- a plain-HTML table of every gym's prices under the map (English and Chinese), built from the gym data in `WallColor.dc.html`.
  It is hidden from visitors for now (`SHOW_PRICE_TABLE = False` in `seo.py`) but stays in the HTML for crawlers
- a hidden plain-HTML list of every recurring calendar event (English and Chinese) with schema.org Event data, built from `Calendar.dc.html`
- `llms-full.txt`: every gym's prices and every event as plain text
- IndexNow: the key file at the root, and `python3 source/indexnow.py` to tell Bing about changed pages after a deploy
- meta description, canonical and `hreflang` links, and schema.org structured data on each page
- `sitemap.xml`, `llms.txt` (a plain summary for AI assistants) and `robots.txt` (welcomes AI crawlers; note GitHub Pages only reads robots.txt at a domain root,
  so it takes effect once the site has its own domain)

Rebuild after any data change so the table, structured data and sitemap dates stay in step with the map.

## Gym row layout (the `G` array)
Each gym is one row in `source/design/WallColor.dc.html`. Position 13 (the last item, index 13) is the street address, e.g. `"242 Butler St, Brooklyn, NY 11217"`.
Positions 14 and 15 are latitude and longitude (decimal degrees, from Google Maps listings), e.g. `40.681352, -73.985426`.
GEO: use it for `streetAddress` in structured data, the hidden price table, `llms.txt` and `llms-full.txt` (keep the price table hidden).
