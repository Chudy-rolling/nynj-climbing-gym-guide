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
| Design & features | `source/design/`, `source/prepare.py`, `source/dc-lite.js`, `source/likes.js`, `source/share.js`, `source/analytics.js`; page layout, phone layout, likes, share button, visit stats, the interface's Chinese text |
| GEO (search engines & AI assistants) | `source/seo.py`, `robots.txt`, `sitemap.xml`, `llms.txt`, meta tags, structured data, the static price table under the map |
| Shared: edit only your own part | `source/build.py`, `source/i18n.js`, `source/site.css`, `README.md`, this file |

Built files at the root (`index.html`, `calendar.html`, `contact.html`, `zh/`, `*.js`, `site.css`) are outputs. Never edit them by hand.

## Every push, in this order
1. `git fetch origin main` and rebase onto it, so you start from what is live, including the other conversation's work.
2. Make your change in `source/`.
3. Rebuild: `python3 source/prepare.py source/design source/src`, then `python3 source/build.py source/src .`
4. Check the pages locally (desktop and phone width, English and `zh/`).
5. Commit and push. If the push is rejected, fetch, rebase and rebuild again. Never force-push and never copy older built files over newer ones.
6. GEO: once the deploy is live, `python3 source/indexnow.py` tells Bing what changed (if this environment can reach api.indexnow.org).

## One source for the data
- Gym prices and details live in the `G` array in `source/design/WallColor.dc.html`. Calendar events live in the `E` array in
  `source/design/Calendar.dc.html`. Everything else (the map, the price table, structured data, `llms.txt`) is generated from them.
- To change a price or an event, change it there (and in the design canvas), then rebuild. Don't edit numbers in generated HTML.
- The working price sheet is https://claude.ai/artifact/VuB2by9QbZA7jyHDnrDXEm. Keep it in step with the `G` array.

## Services the site uses
- Contact form: Tally form `GervML` (https://tally.so/r/GervML), embedded on the Contact page.
- Visit stats and likes: GoatCounter, code `nynj-climbing` (https://nynj-climbing.goatcounter.com). Likes are the event `like`.
  Opening any page with `?notrack` stops counting that browser (the owner's own visits); `?track` undoes it.
