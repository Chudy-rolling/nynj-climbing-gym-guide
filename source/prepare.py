"""Turn the design files (*.dc.html from the Claude Design canvas) into the site's page sources."""
import re, sys, os, json, html
SRC, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citydata
CFG = citydata.site()
citydata.require_match(SRC)   # the designs carry a copy of cities/<city>/*.json; stop if they differ
E = lambda t: html.escape(t, quote=False)
# Literal text in the designs that the config replaces (the canvas keeps the literal text).
CFG_SWAPS = [("Gym Topo<span class=\"brand-sub\"", E(CFG["brand"]) + "<span class=\"brand-sub\""), (">NYC &amp; North Jersey</span>", ">" + E(CFG["city_en"]) + "</span>"),
             ("Find your climbing gym in NYC &amp; New Jersey", E(CFG["home_h1_en"]))]
os.makedirs(OUT, exist_ok=True)
def sub(s, old, new, f):
    assert s.count(old) == 1, (f, old[:70], s.count(old))
    return s.replace(old, new)
for f in ["WallColor.dc.html", "Calendar.dc.html", "Contact.dc.html"]:
    s = open(os.path.join(SRC, f), encoding="utf-8").read()
    for a, b in CFG_SWAPS:
        s = s.replace(a, b)
    s = re.sub(r'^<div style="width: 1280px; (min-)?height: \d+px;', '<div class="pg" style="width: 1280px; height: auto;', s, count=1, flags=re.M)
    s = s.replace('<header style="', '<header class="hd" style="', 1).replace('<nav style="', '<nav class="nav" style="', 1)
    s = s.replace('  </header>', '    <a class="lang" href="#" data-lang-toggle style="font-size: 14px; font-weight: 700; color: #3B5020; text-decoration: none; border: 1.5px solid #3B5020; border-radius: 999px; padding: 4px 12px">中文</a>\n  </header>', 1)
    s = s.replace('<h1 style="', '<h1 class="h1" style="', 1)
    s = re.sub(r'<a href="#"( aria-current="page")', lambda m: '<a href="%s"%s' % (f, m.group(1)), s)
    s = s.replace('<section aria-label="Like this guide" style="', '<section class="likecard" aria-label="Like this guide" style="', 1)
    # Share button: the design's demo logic becomes the real one in share.js.
    s, n = re.subn(r'      share: \{ open: this\.state\.shareOpen.*?sites: \[[^\]]*\] \},', '      share: window.siteShare(),', s, flags=re.S)
    assert n == 1, (f, "share")
    s = sub(s, '<a href="#" style="display: flex; align-items: center; justify-content: center; min-height: 34px;', '<a href="{{ x.href }}" target="_blank" rel="noopener" data-share="{{ x.id }}" style="display: flex; align-items: center; justify-content: center; min-height: 34px;', f)
    s = sub(s, '>{{ x }}</a>', '>{{ x.label }}</a>', f)
    s = s.replace('<div role="dialog" aria-label="Share this guide" style="', '<div class="sharebox" role="dialog" aria-label="Share this guide" style="', 1)
    kind = "bar" if f == "Calendar.dc.html" else "card"
    s, n = re.subn(r'      like: \(\(\) => \{.*?\}\)\(\),', '      like: window.siteLike("%s"),' % kind, s, flags=re.S)
    assert n == 1, (f, "like")
    if f == "WallColor.dc.html":
        # "See full details" opens the gym's own page here (the canvas keeps the link to the gym's website).
        s = sub(s, '<a href="{{ sel.url }}" target="_blank" rel="noopener" style="', '<a href="{{ sel.page }}" style="', f)
        s = sub(s, "    const COND = {", '    const pageOf = n => "gyms/" + n.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + ".html";\n    const COND = {', f)
        s, n = re.subn(r"(\burl: URL\[s\[0\]\])", r"\1, page: pageOf(s[0])", s)
        assert n == 1, (f, "sel.url")
        s = sub(s, '<div style="flex: 1; display: grid; grid-template-columns: 420px minmax(0, 1fr); min-height: 0">', '<div id="map" class="mapgrid" style="flex: 1; display: grid; grid-template-columns: 420px minmax(0, 1fr); min-height: 0; height: 733px">', f)
        s = re.sub(r'<div style="(padding: \d+px 32px \d+px 48px;)', r'<div class="side" style="\1', s, count=1)
        s = sub(s, '<div style="flex: 1; display: flex; flex-direction: column; gap: 20px; margin-top: 10px">', '<div class="filters" style="flex: 1; display: flex; flex-direction: column; gap: 20px; margin-top: 10px">', f)
        s = sub(s, '<div style="display: flex; gap: 6px; flex-wrap: nowrap">', '<div class="tg" style="display: flex; gap: 6px; flex-wrap: nowrap">', f)
        s = sub(s, '<div style="position: relative; margin: 28px 48px 36px 0; background: #CFE3EE;', '<div class="mapbox" style="position: relative; margin: 28px 48px 36px 0; background: #CFE3EE;', f)
        s = sub(s, '<div style="position: absolute; left: 64%; right: 2.5%; top: 4%;', '<div class="card" style="position: absolute; left: 64%; right: 2.5%; top: 4%;', f)
        s = sub(s, '<div style="position: absolute; left: 64%; right: 2.5%; bottom: 14px;', '<div class="attrib" style="position: absolute; left: 64%; right: 2.5%; bottom: 14px;', f)
    if f == "Calendar.dc.html":
        for old in ['<div style="padding: 36px 48px 0;', '<div style="padding: 22px 48px 16px;', '<div style="padding: 0 48px 12px;', '<div style="padding: 20px 48px 40px;']:
            s = sub(s, old, old.replace('<div style', '<div class="pad" style'), f)
        s = sub(s, '<div style="margin: 0 48px 12px; background: #FFFFFF;', '<div class="pad detail" style="margin: 0 48px 12px; background: #FFFFFF;', f)
        s = sub(s, '<div style="display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: 28px; align-items: stretch">', '<div class="dgrid" style="display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: 28px; align-items: stretch">', f)
        s = sub(s, 'repeat(auto-fit, minmax(380px, 1fr))', 'repeat(auto-fit, minmax(min(380px, 100%), 1fr))', f)
        s = sub(s, '<div style="margin: 0 48px; background: #FFFFFF; border: 1px solid #DDE3CF; border-radius: 10px; overflow: hidden">', '<div class="calwrap" style="margin: 0 48px; background: #FFFFFF; border: 1px solid #DDE3CF; border-radius: 10px; overflow: hidden">', f)
        s = sub(s, '<p style="margin: 0; white-space: nowrap">', '<p class="foot" style="margin: 0; white-space: nowrap">', f)
        s = s.replace('class="likecard" aria-label="Like this guide" style="margin: 8px 48px 40px;', 'class="likebar" aria-label="Like this guide" style="margin: 8px 48px 40px;')
    if f == "Contact.dc.html":
        s = sub(s, '<div style="display: grid; grid-template-columns: 440px minmax(0, 1fr); gap: 56px; padding: 48px 48px 56px">', '<div class="cgrid" style="display: grid; grid-template-columns: 440px minmax(0, 1fr); gap: 56px; padding: 48px 48px 56px">', f)
    open(os.path.join(OUT, f), "w", encoding="utf-8").write(s)
print("prepared")
