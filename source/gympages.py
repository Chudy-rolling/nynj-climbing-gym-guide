"""One page per gym: gyms/<slug>.html and zh/gyms/<slug>.html.

Prices, address, student terms and the gym's link come from the G array (through seo.Site); boards, training, classes and
transit come from gymdata.py. The design is on the canvas: GymPage.dc.html and GymPagePhone.dc.html. Styles: .gp-* in site.css.
"""
import html, json, re
from urllib.parse import quote
from gymdata import GYMS, CHECKED
from gymicons import svg
import seo

E = lambda t: html.escape(str(t), quote=True)
MON = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ICON = {"Bouldering": "boulder", "Top rope": "toprope", "Lead": "lead", "Auto belay": "auto", "Speed wall": "speed",
        "Kilter": "kilter", "Tension": "tension", "MoonBoard": "moon", "Spray wall": "spray", "Weights": "weights", "Machines": "machines",
        "Hangboard": "hangboard", "Campus": "campus", "Sauna": "sauna", "Showers": "shower", "Lockers": "locker", "Yoga": "yoga", "Fitness": "fitness",
        "Workspace": "desk", "Kids area": "kids", "Café": "cafe"}
ZH = {"Bouldering": "抱石", "Top rope": "顶绳", "Lead": "先锋", "Auto belay": "自动保护", "Speed wall": "速度墙", "Spray wall": "Spray wall",
      "Weights": "自由重量", "Machines": "器械", "Hangboard": "指力板", "Campus": "Campus", "Sauna": "桑拿", "Showers": "淋浴", "Lockers": "储物柜",
      "Yoga": "瑜伽", "Fitness": "健身", "Workspace": "办公区", "Kids area": "儿童区", "Café": "咖啡吧", "Climbing": "攀岩", "Climbing class": "攀岩课",
      "Routes": "线路", "Boards": "训练板", "Training": "训练", "Recovery": "恢复", "Classes": "课程", "V grades": "抱石难度", "Rope grades": "绳索难度", "Reset": "换线",
      "Included in": "包含在", "Day pass": "日票", "Day pass ×1": "日票 1 节", "Monthly": "月会员", "With rental shoes": "含租鞋", "Student": "学生价", "Initiation fee": "入会费",
      "Pays off, 1st month": "首月回本", "Pays off after": "之后每月回本", "Pays off": "回本次数", "None": "无", "None listed": "未列出", "Not listed": "未列出",
      "Not mentioned on the gym website": "岩馆官网没有提到", "Suggest a fix": "帮忙纠错", "Gym website": "岩馆官网", "not mentioned": "官网没有提到",
      "Light Rail": "轻轨", "Space": "空间", "Prices": "价格", "Nearest stations": "最近的车站"}
R, GR, O, Y, B = "r", "g", "o", "y", "b"
COLOR = dict([(x, R) for x in "123"] + [(x, GR) for x in "456"] + [(x, O) for x in "BDFM"] + [(x, Y) for x in "NQRW"] + [(x, B) for x in "ACE"]
             + [("G", "lg"), ("L", "gy"), ("7", "p"), ("J", "br"), ("Z", "br")])

def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def dst(name):
    return "gyms/%s.html" % slug(name)

PAGES = [dst(g["name"]) for g in GYMS]
_BY = {dst(g["name"]): g for g in GYMS}

def reset_label(v, zh, short):
    """'Every 5–6 weeks' in the page's language; the short form is for phones."""
    m = re.match(r"Every (?:([\d–]+) )?weeks?$", v)
    n = m.group(1)
    if zh: return "每 %s 周" % n if n else "每周"
    return ("%s weeks" % n if n else "Weekly") if short else v

def _title(name, zh):
    return ("%s：价格、交通、设施 · %s" if zh else "%s: prices, transit, facilities · %s") % (name, seo.SITE["brand_zh"] if zh else seo.SITE["brand"])

def _desc(site, lang, g):
    p = next(x for x in site.gyms if x[0] == g["name"])
    zh = lang == "zh"
    t = (lambda s: ZH.get(s, s)) if zh else (lambda s: s)
    has = [k for d in (g["climbing"], g["boards"], g["training"], g["recovery"]) for k, v in d.items() if v]
    s = ("%s：日票 $%s，月会员 $%s。" if zh else "%s: $%s day pass, $%s monthly. ") % (g["name"], p[4], p[6])
    if g["transit"]:
        a, l, m, _ = g["transit"][0]
        s += ("%s 站（%s）步行 %d 分钟。" if zh else "%s (%s) is a %d minute walk. ") % (a, l, m)
    return s + ("官网列出：%s。" % "、".join(map(t, has)) if zh else "Listed by the gym: %s." % ", ".join(x.lower() if x not in ("Kilter", "Tension", "MoonBoard") else x for x in has))

# seo.Site writes the head for every page; teach it the description of a gym page.
_site_desc = seo.Site.desc
seo.Site.desc = lambda self, lang, d: _desc(self, lang, _BY[d]) if d in _BY else _site_desc(self, lang, d)

def _hold(label, icon, on, t, extra="", small=None):
    glyph = '<b class="gp-g">%s</b>' % icon[2:] if icon.startswith("T:") else svg(icon)
    name = '<span class="gp-lg">%s</span><span class="gp-sm">%s</span>' % (E(label), E(small)) if small and small != label else E(label)
    return '<li class="gp-item%s"%s><span class="gp-hold">%s</span><span class="gp-name">%s%s</span></li>' % (
        "" if on else " off", extra, glyph, name, "" if on else '<span class="gp-vh">, %s</span>' % E(t("not mentioned")))

def _row(head, items):
    return '<section class="gp-row"><h2>%s</h2><ul>%s</ul></section>' % (E(head), "".join(items))

def _board(g, zh, t):
    pick = lambda d: [_hold(t(k), ICON[k], v, t) for k, v in d.items() if v is not None]
    rows = [_row(t("Climbing"), pick(g["climbing"]))]
    routes = []
    if g["v_grades"] is not None: routes.append(_hold(g["v_grades"] or t("V grades"), "T:V", bool(g["v_grades"]), t))
    if g["rope_grades"] is not None: routes.append(_hold(g["rope_grades"] or t("Rope grades"), "T:5.", bool(g["rope_grades"]), t))
    rs = g["reset"]
    routes.append(_hold(reset_label(rs, zh, False), "reset", 1, t, small=reset_label(rs, zh, True)) if rs else _hold(t("Reset"), "reset", 0, t))
    rows.append(_row(t("Routes"), routes))
    rows.append(_row(t("Boards"), pick(g["boards"]) + ([_hold(g["other_board"], "board", 1, t)] if g["other_board"] else [])))
    rows.append(_row(t("Training"), pick(g["training"])))
    rows.append(_row(t("Recovery"), pick(g["recovery"])))
    def included(dp, mo):
        if not (dp or mo): return []
        out = ['<li class="gp-inc">%s</li>' % E(t("Included in"))]
        if dp: out.append(_hold(t("Day pass ×1" if dp == 2 else "Day pass"), "ticket", 1, t, ' data-pass="day"'))
        if mo: out.append(_hold(t("Monthly"), "card", 1, t, ' data-pass="month"'))
        return out
    cls = pick(g["classes"])
    inc = included(*g["included"]) if any(g["classes"].values()) else []
    offered, free, dp = g["climbing_class"]
    linc = included(dp, free) if offered else []
    lesson = _hold(t("Climbing class" if zh else "Climbing"), "book", offered, t, ' data-first' if inc or linc else "")
    rows.append(_row(t("Classes"), cls + inc + [lesson] + linc))
    return '<div class="gp-board">%s<p class="gp-legend"><span aria-hidden="true"></span>%s</p></div>' % ("".join(rows), E(t("Not mentioned on the gym website")))

def _transit(g, p, zh, t):
    if not g["transit"]: return ""
    li = []
    for name, lines, mins, origin in g["transit"]:
        if re.fullmatch(r"[A-Z0-9]( [A-Z0-9])*", lines):
            b = "".join('<i class="gp-line %s">%s</i>' % (COLOR[x], x) for x in lines.split())
        else:
            b = "".join('<i class="gp-rail">%s</i>' % E(t(x)) for x in lines.split(" · "))
        url = "https://www.google.com/maps/dir/?api=1&origin=%s&destination=%s&travelmode=walking" % (quote(origin), quote(g["name"] + ", " + p[13]))
        aria = ("从 %s 步行 %d 分钟，在 Google 地图打开路线" if zh else "%s: %d minute walk, open the route in Google Maps") % (name, mins)
        li.append('<li><span class="gp-st"><b>%s</b><span class="gp-lines">%s</span></span><a href="%s" target="_blank" rel="noopener" aria-label="%s">%s<b>%d</b><u>%s</u></a></li>' % (
            E(name), b, E(url), E(aria), svg("walk", "gp-walk"), mins, "分钟" if zh else "min"))
    return '<section class="gp-card gp-transit" aria-label="%s"><ul>%s</ul></section>' % (E(t("Nearest stations")), "".join(li))

def _prices(site, p, zh, t):
    n = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
    row = lambda a, b, sub="": '<div><dt>%s%s</dt><dd>%s</dd></div>' % (E(t(a)), "<small>%s</small>" % E(sub) if sub else "", E(b))
    day, month, fee = p[4], p[6], p[11]
    cond = site.cond.get(p[0]) if p[5] is not None else ""
    d = row("With rental shoes", "$%s" % p[3] if p[3] is not None else t("Not listed")) + row(
        "Student", "$%s" % p[5] if p[5] is not None else t("None listed"), site.t("zh" if zh else "en", cond) if cond else "")
    visits, per = (lambda v: "%s 次" % n(v), lambda v: "每月 %s 次" % n(v)) if zh else (lambda v: "%s visits" % n(v), lambda v: "%s visits/mo" % n(v))
    if fee: m = row("Initiation fee", "$%s" % fee) + row("Pays off, 1st month", visits((month + fee) / day)) + row("Pays off after", per(month / day))
    else: m = row("Initiation fee", t("None")) + '<div><dt>%s</dt><dd>%s</dd></div>' % (E("回本次数" if zh else "Pays off after"), E(per(month / day)))
    tone = "mint" if day < 25 else "yellow" if day < 35 else "pink"
    card = lambda name, amt, cls, rows: '<section class="gp-card gp-price"><h2><span class="gp-amt %s">$%s</span>%s</h2><dl>%s</dl></section>' % (cls, amt, E(t(name)), rows)
    return card("Day pass", day, tone, d) + card("Monthly", month, "dark", m), tone

def _ld(site, g, p, lang):
    has = [k for d in (g["climbing"], g["boards"], g["training"], g["recovery"], g["classes"], g["space"]) for k, v in d.items() if v]
    o = {"@context": "https://schema.org", "@type": "ExerciseGym", "name": g["name"], "url": site.url.get(g["name"]), "address": site.postal(p),
         "geo": {"@type": "GeoCoordinates", "latitude": p[14], "longitude": p[15]}, "mainEntityOfPage": site.page_url(lang, dst(g["name"])),
         "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": k, "value": True} for k in has],
         "makesOffer": [{"@type": "Offer", "name": a, "price": v, "priceCurrency": "USD"} for a, v in
                        (("Day pass", p[4]), ("Day pass with rental shoes", p[3]), ("Student day pass", p[5]), ("Monthly membership", p[6])) if v is not None]}
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False).replace("</", "<\\/")

def render(site, name_dst, lang, V):
    g = _BY[name_dst]; zh = lang == "zh"
    t = (lambda s: ZH.get(s, s)) if zh else (lambda s: s)
    p = next(x for x in site.gyms if x[0] == g["name"])
    root, home = ("../../", "../") if zh else ("../", "../")   # shared files; pages in the same language
    other = ("../../" if zh else "../zh/") + name_dst
    title = html.escape(_title(g["name"], zh), quote=False)
    prices, tone = _prices(site, p, zh, t)
    S = seo.SITE
    y, mo, d = CHECKED
    pin = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"><path d="M12 22s7-7 7-12.500a7 7 0 0 0-14 0C5 15 12 22 12 22z"/><path d="M12 7a2.500 2.500 0 1 0 .01 0"/></svg>'
    return """<!doctype html>
<html lang="%(hl)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
%(head)s
%(ld)s
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anybody:wdth,wght@50..150,100..900&amp;family=Atkinson+Hyperlegible:wght@400;700&amp;display=swap">
<link rel="stylesheet" href="%(root)ssite.css?v=%(V)s">
<script src="%(root)si18n.js?v=%(V)s"></script>
<script src="%(root)sanalytics.js?v=%(V)s"></script>
</head>
<body class="sp gp">
<header class="sp-hd">
<span class="sp-brand">%(brand)s<span class="brand-sub">%(city)s</span></span>
<nav><a href="%(home)sindex.html">%(map)s</a><a href="%(home)sstudents.html">%(stu)s</a><a href="%(home)scalendar.html">%(cal)s</a></nav>
<a class="sp-contact" href="%(home)scontact.html">%(con)s</a>
%(share)s
<a class="sp-lang" href="%(other)s" hreflang="%(ohl)s" data-lang-toggle>%(ol)s</a>
</header>
<main class="gp-main" data-tone="%(tone)s">
<div class="gp-top"><div><h1>%(name)s</h1><a class="gp-addr" href="%(maps)s" target="_blank" rel="noopener">%(pin)s%(addr)s</a></div>
<a class="gp-site" href="%(url)s" target="_blank" rel="noopener">%(site)s</a></div>
<div class="gp-cols"><div class="gp-left">%(prices)s%(transit)s%(space)s</div>%(board)s</div>
<p class="gp-foot"><span class="gp-date">%(date)s</span><a href="%(home)scontact.html">%(fix)s</a></p>
</main>
%(js)s
</body>
</html>
""" % dict(hl="zh-Hans" if zh else "en", title=title, head=site.head(lang, name_dst, title), ld=_ld(site, g, p, lang), root=root, home=home, V=V,
           brand=E(S["brand_zh"] if zh else S["brand"]), city=E(S["city_zh"] if zh else S["city_en"]), map="地图" if zh else "Map", stu="学生优惠" if zh else "Student discounts",
           cal="日历" if zh else "Calendar", con="联系我们" if zh else "Contact", share=seo.STUDENT_SHARE_HTML[lang], other=other, ohl="en" if zh else "zh-Hans", ol="EN" if zh else "中文",
           tone=tone, name=E(g["name"]), maps=E("https://www.google.com/maps/search/?api=1&query=" + quote(g["name"] + ", " + p[13])), pin=pin, addr=E(p[13]), url=E(site.url[g["name"]]),
           site=E(t("Gym website")), prices=prices, transit=_transit(g, p, zh, t), board=_board(g, zh, t),
           space='<section class="gp-card gp-space" aria-label="%s"><ul>%s</ul></section>' % (E(t("Space")), "".join(_hold(t(k), ICON[k], v, t) for k, v in g["space"].items())),
           date="核对于 %d 年 %d 月 %d 日" % (y, mo, d) if zh else "Checked %s %d, %d" % (MON[mo], d, y), fix=E(t("Suggest a fix")), js=seo.STUDENT_SHARE_JS)
