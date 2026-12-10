import re, sys, os, shutil, hashlib
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TITLES = {"index.html": "NYNJ Climbing Gym Guide · Find your climbing gym in NYC &amp; New Jersey", "calendar.html": "Calendar · NYNJ Climbing Gym Guide", "contact.html": "Contact · NYNJ Climbing Gym Guide"}
PAGES = {"WallColor.dc.html": "index.html", "Calendar.dc.html": "calendar.html", "Contact.dc.html": "contact.html"}
TALLY = '''<div style="background: #FFFFFF; border: 1px solid #DDE3CF; border-radius: 12px; padding: 20px 28px; align-self: start">
      <iframe id="tally-form" data-tally-src="https://tally.so/embed/GervML?alignLeft=1&amp;hideTitle=1&amp;transparentBackground=1&amp;dynamicHeight=1" loading="lazy" width="100%" height="900" frameborder="0" marginheight="0" marginwidth="0" title="Help update the NYNJ Climbing Gym Guide"></iframe>
    </div>'''
HERE = os.path.dirname(os.path.abspath(__file__))
V = hashlib.md5(b"".join(open(os.path.join(HERE, f), "rb").read() for f in ["dc-lite.js", "i18n.js", "site.css", "analytics.js", "likes.js"])).hexdigest()[:8]
for src, dst in PAGES.items():
    s = open(os.path.join(SRC, src), encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", s, re.S).group(1)
    xdc = "<template id=\"dc-tpl\">" + re.search(r"<x-dc>(.*?)</x-dc>", s, re.S).group(1) + "</template>"
    js = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)
    for a, b in PAGES.items():
        xdc = xdc.replace('href="%s"' % a, 'href="%s"' % b)
    extra = ""
    if src == "Contact.dc.html":
        xdc, n = re.subn(r"<form .*?</form>", TALLY, xdc, flags=re.S)
        assert n == 1
        extra = '''<script>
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
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="site.css?v={V}">
<title>{TITLES[dst]}</title>
<style>x-dc{{display:none}} body{{margin:0;background:#F4F7EE}} #dc-root>div{{margin:0 auto}}</style>
<script src="i18n.js?v={V}"></script>
<script src="analytics.js?v={V}"></script>
<script src="likes.js?v={V}"></script>
<script src="dc-lite.js?v={V}"></script>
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
    open(os.path.join(OUT, dst), "w", encoding="utf-8").write(page)
for fn in ["dc-lite.js", "i18n.js", "site.css", "analytics.js", "likes.js"]:
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), OUT)
open(os.path.join(OUT, ".nojekyll"), "w").close()
print("built", os.listdir(OUT))
