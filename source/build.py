import re, sys, os, shutil, hashlib, json, html
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.json"), encoding="utf-8"))
_e = lambda t: html.escape(t, quote=False)
TITLES = {"index.html": _e(CFG["home_title_en"]), "calendar.html": "Calendar · %s %s" % (_e(CFG["brand"]), _e(CFG["city_en"])), "contact.html": "Contact · %s %s" % (_e(CFG["brand"]), _e(CFG["city_en"]))}

def i18n_text():
    """i18n.js with the city placeholders filled from site.json."""
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "i18n.js"), encoding="utf-8").read()
    for k, v in {"__BRAND__": CFG["brand"], "__BRAND_ZH__": CFG["brand_zh"], "__CITY_EN__": CFG["city_en"], "__CITY_ZH__": CFG["city_zh"], "__HOME_H1_EN__": CFG["home_h1_en"], "__HOME_H1_ZH__": CFG["home_h1_zh"], "__HOME_TITLE_EN__": CFG["home_title_en"], "__HOME_TITLE_ZH__": CFG["home_title_zh"]}.items():
        s = s.replace(k, v)
    return s.encode("utf-8")

PAGES = {"WallColor.dc.html": "index.html", "Calendar.dc.html": "calendar.html", "Contact.dc.html": "contact.html"}
TALLY = '''<div style="background: #FFFFFF; border: 1px solid #DDE3CF; border-radius: 12px; padding: 20px 28px; align-self: start">
      <iframe id="tally-form" data-tally-src="https://tally.so/embed/GervML?alignLeft=1&amp;hideTitle=1&amp;transparentBackground=1&amp;dynamicHeight=1" loading="lazy" width="100%" height="900" frameborder="0" marginheight="0" marginwidth="0" title="Help update the NYNJ Climbing Gym Guide"></iframe>
    </div>'''
HERE = os.path.dirname(os.path.abspath(__file__))
V = hashlib.md5(b"".join(i18n_text() if f == "i18n.js" else open(os.path.join(HERE, f), "rb").read() for f in ["dc-lite.js", "i18n.js", "site.css", "analytics.js", "likes.js", "share.js"])).hexdigest()[:8]
sys.path.insert(0, HERE)
from seo import Site, ZH_TITLES
SITE = Site(SRC, HERE)
LANGS = ["en", "zh"]
for src, dst in PAGES.items():
    for lang in LANGS:
        P = "../" if lang == "zh" else ""
        s = open(os.path.join(SRC, src), encoding="utf-8").read()
        title = re.search(r"<title>(.*?)</title>", s, re.S).group(1)
        xdc = "<template id=\"dc-tpl\">" + re.search(r"<x-dc>(.*?)</x-dc>", s, re.S).group(1) + "</template>"
        js = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)
        for a, b in list(PAGES.items()) + [("StudentPrices.dc.html", "students.html")]:
            xdc = xdc.replace('href="%s"' % a, 'href="%s"' % b)
        toggle = "../" + dst if lang == "zh" else "zh/" + dst
        xdc = xdc.replace('href="#" data-lang-toggle', 'href="%s" hreflang="%s" data-lang-toggle' % (toggle, "en" if lang == "zh" else "zh-Hans"))
        title_txt = ZH_TITLES[dst] if lang == "zh" else TITLES[dst]
        extra = SITE.gym_table(lang) if dst == "index.html" else (SITE.events_section(lang) if dst == "calendar.html" else "")
        if src == "Contact.dc.html":
            xdc, n = re.subn(r"<form .*?</form>", TALLY, xdc, flags=re.S)
            assert n == 1
            extra += '''<script>
(function () {
  // Pass ?gym=... from this page's address on to the form, so it opens with that gym picked.
  var q = location.search.replace(/^\\?/, "");
  function go() {
    var f = document.getElementById("tally-form");
    if (!f) return setTimeout(go, 50);
    if (q) f.setAttribute("data-tally-src", f.getAttribute("data-tally-src") + "&" + q);
    var s = document.createElement("script"); s.src = "https://tally.so/widgets/embed.js";
    s.onload = function () { if (window.Tally) Tally.loadEmbeds(); };
    document.body.appendChild(s);
  }
  window.addEventListener("load", go);
})();
</script>'''
        page = f'''<!doctype html>
<html lang="{"zh-Hans" if lang == "zh" else "en"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="{P}site.css?v={V}">
<title>{title_txt}</title>
{SITE.head(lang, dst, title_txt)}
<style>x-dc{{display:none}} body{{margin:0;background:#F4F7EE}} #dc-root>div{{margin:0 auto}}</style>
<script src="{P}i18n.js?v={V}"></script>
<script src="{P}analytics.js?v={V}"></script>
<script src="{P}likes.js?v={V}"></script>
<script src="{P}share.js?v={V}"></script>
<script src="{P}dc-lite.js?v={V}"></script>
</head>
<body>
{xdc}
<script>
{js}
window.Component = Component;
</script>
{extra}
</body>
</html>
'''
        d = os.path.join(OUT, "zh") if lang == "zh" else OUT
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, dst), "w", encoding="utf-8").write(page)
for fn in ["dc-lite.js", "i18n.js", "site.css", "analytics.js", "likes.js", "share.js"]:
    if fn == "i18n.js":
        open(os.path.join(OUT, fn), "wb").write(i18n_text())
    else:
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), OUT)
open(os.path.join(OUT, ".nojekyll"), "w").close()
for lang in LANGS:
    d = os.path.join(OUT, "zh") if lang == "zh" else OUT
    open(os.path.join(d, "students.html"), "w", encoding="utf-8").write(SITE.student_page(lang).replace("{V}", V))
import gympages
for lang in LANGS:
    d = os.path.join(OUT, "zh", "gyms") if lang == "zh" else os.path.join(OUT, "gyms")
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for dst in gympages.PAGES:
        open(os.path.join(OUT, "zh" if lang == "zh" else "", dst), "w", encoding="utf-8").write(gympages.render(SITE, dst, lang, V))
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(SITE.sitemap(list(PAGES.values()) + ["students.html"] + gympages.PAGES))
open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(SITE.robots())
open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(SITE.llms())
from seo import INDEXNOW_KEY
open(os.path.join(OUT, INDEXNOW_KEY + ".txt"), "w", encoding="utf-8").write(INDEXNOW_KEY)
open(os.path.join(OUT, "llms-full.txt"), "w", encoding="utf-8").write(SITE.llms_full())
print("built", sorted(os.listdir(OUT)), sorted(os.listdir(os.path.join(OUT, "zh"))))
