# NYNJ Climbing Gym Guide

Compare climbing gyms in NYC and North Jersey: day passes, memberships, student deals and community nights.
Prices are as listed by each gym. No ads, no affiliate links.

Live site: https://chudy-rolling.github.io/nynj-climbing-gym-guide/

## How the site is built
`source/src/*.dc.html` hold each page's markup and logic. Run `python3 source/build.py source/src .` to rebuild
`index.html`, `calendar.html` and `contact.html`. `source/dc-lite.js` renders the pages, `source/i18n.js` holds the Chinese
translations (open any page with `?lang=zh`), and `source/site.css` holds the phone layout.
