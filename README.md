# NYNJ Climbing Gym Guide

Compare climbing gyms in NYC and North Jersey: day passes, memberships, student deals and community nights.
Prices are as listed by each gym. No ads, no affiliate links.

Live site: https://chudy-rolling.github.io/nynj-climbing-gym-guide/

## How the site is built
`source/src/*.dc.html` hold each page's markup and logic. Run `python3 source/build.py source/src .` to rebuild
`index.html`, `calendar.html` and `contact.html`. `source/dc-lite.js` renders the pages, `source/i18n.js` holds the Chinese
translations, and `source/site.css` holds the phone layout.

## Chinese pages, search engines and AI assistants
The build writes every page twice: English at the root and Chinese under `zh/` (old `?lang=zh` links redirect there).
`source/seo.py` adds what crawlers need, because most AI crawlers don't run JavaScript:
- a plain-HTML table of every gym's prices under the map (English and Chinese), built from the gym data in `WallColor.dc.html`
- meta description, canonical and `hreflang` links, and schema.org structured data on each page
- `sitemap.xml` and `robots.txt` (welcomes AI crawlers; note GitHub Pages only reads robots.txt at a domain root,
  so it takes effect once the site has its own domain)

Rebuild after any data change so the table, structured data and sitemap dates stay in step with the map.
