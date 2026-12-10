# NYNJ Climbing Gym Guide

Compare climbing gyms in NYC and North Jersey: day passes, memberships, student deals and community nights.
Prices are as listed by each gym. No ads, no affiliate links.

Live site: https://chudy-rolling.github.io/nynj-climbing-gym-guide/

## How the site is built
1. `source/design/*.dc.html` are the confirmed designs, copied from the Claude Design canvas.
2. `python3 source/prepare.py source/design source/src` adds the site hooks (phone layout classes, language switch, likes).
3. `python3 source/build.py source/src .` writes `index.html`, `calendar.html` and `contact.html`.

`source/dc-lite.js` renders the pages, `source/i18n.js` holds the Chinese translations (open any page with `?lang=zh`),
`source/site.css` holds the phone layout, `source/analytics.js` counts visits with GoatCounter and
`source/likes.js` handles the like button.
