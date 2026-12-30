# Working on the NYNJ Climbing Gym Guide

More than one Claude conversation works on this repo at the same time. Follow these rules so no one's work is lost or done twice.

## The owner's rules
- **Show visible changes in the design first.** Anything a visitor can see (layout, text, a new section, a new feature) goes into the
  Claude Design canvas first (https://claude.ai/artifact/B8fHuy72DrFpjfkSr71MGb). Push it to the site only after the owner says yes there.
  Changes visitors can't see (meta tags, structured data, sitemap, robots.txt, llms.txt, build fixes) don't need this step.
- Only sourced, objective data. No ads, no affiliate links. The site stays independent of the owner's future brand.
- Prices are shown as each gym lists them (not tax-inclusive). Scope: NYC and North Jersey gyms only.

## Who works on what
| Conversation | Owns |
| --- | --- |
| Design & features | `source/design/`, `source/prepare.py`, `source/dc-lite.js`, `source/likes.js`, `source/share.js`, `source/analytics.js`, `source/gympages.py`, `source/gymdata.py`, `source/gymicons.py`, `source/citydata.py`, `source/cities/`, `tools/mapgen/`; gym pages (`gyms/`), page layout, phone layout, likes, share button, visit stats, the interface's Chinese text |
| GEO (search engines & AI assistants) | `source/seo.py`, `robots.txt`, `sitemap.xml`, `llms.txt`, meta tags, structured data, the static price table under the map |
| Shared: edit only your own part | `source/build.py`, `source/i18n.js`, `source/site.css`, `README.md`, this file |

Built files at the root (`index.html`, `calendar.html`, `contact.html`, `gyms/`, `zh/`, `*.js`, `site.css`) are outputs. Never edit them by hand.

## Every push, in this order
1. `git fetch origin main` and rebase onto it, so you start from what is live, including the other conversation's work.
2. Make your change in `source/`.
3. Rebuild: `python3 source/prepare.py source/design source/src`, then `python3 source/build.py source/src .`
4. Check the pages locally (desktop and phone width, English and `zh/`).
5. Commit and push. If the push is rejected, fetch, rebase and rebuild again. Never force-push and never copy older built files over newer ones.
6. GEO: once the deploy is live, `python3 source/indexnow.py` tells Bing what changed (if this environment can reach api.indexnow.org).

## One source for the data
- Everything about a city lives in `source/cities/<city>/` (now only `nynj`): `gyms.json` (prices, address, student terms, website),
  `events.json` (`weekly`, `off` = a weekly event skipped on one date, `once` = one-time events, on the page only), `facilities.json`
  (what the gym pages show beyond prices), `map.json` (drawn by `tools/mapgen`, never by hand) and `city.json` (the city's names).
  The map, the price table, the gym pages, structured data and `llms.txt` are generated from them. Don't edit numbers in generated HTML.
- `source/design/WallColor.dc.html` and `Calendar.dc.html` carry a copy of that data so they work on the canvas. The build stops if the two differ:
  - changed the JSON: `python3 source/citydata.py push`, then update the canvas with the new design files;
  - a design came from the canvas with new data in it: `python3 source/citydata.py pull`.
- `facilities.json` holds only what the gym's own website says: 1 = listed, 0 = not mentioned (dashed on the page), null = ruled out.
  Each gym names its source page. When you recheck gyms, update `checked`: it is the date on every gym page.
- Added, moved or removed a gym: `python3 tools/mapgen/mapgen.py nynj`, then `push`, build, and `tools/mapgen/check.py`.
- The working price sheet is https://claude.ai/artifact/VuB2by9QbZA7jyHDnrDXEm. Keep it in step with `gyms.json`.

## Services the site uses
- Contact form: Tally form `GervML` (https://tally.so/r/GervML), embedded on the Contact page.
- Visit stats and likes: GoatCounter, code `nynj-climbing` (https://nynj-climbing.goatcounter.com). Likes are the event `like`.
  Opening any page with `?notrack` stops counting that browser (the owner's own visits); `?track` undoes it.
