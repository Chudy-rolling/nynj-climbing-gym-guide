"""Crawler-friendly extras for the build: a static gym table, meta tags, structured data, sitemap and robots.txt.

AI crawlers and many search bots do not run JavaScript, so everything they should be able to quote
(the gym prices) is also written into the HTML here, in English and in Chinese.
"""
import re, os, json, html as H
import json as _json, os as _os
from citydata import site as _site
SITE = _site()   # brand from site.json, city names from cities/<city>/city.json

BASE = "https://chudy-rolling.github.io/nynj-climbing-gym-guide/"
# The price table under the map stays in the HTML for search engines and AI assistants either way.
# False hides it from visitors (owner hasn't approved showing it yet); set True once it's confirmed in the design canvas.
SHOW_PRICE_TABLE = False
# IndexNow (Bing, Yandex and others): the key is public by design; it only proves the pings come from this site.
INDEXNOW_KEY = "5d16a326d1ccaadd884f2f2650ad50b0"
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
CLIMB_ZH = {"Bouldering": "抱石", "top rope": "顶绳", "lead": "先锋", "auto belay": "自动保护", "speed wall": "速度墙", "roped climbing": "绳索攀岩", "Top rope": "顶绳"}
STATE_ZH = {"NY": "纽约", "NJ": "新泽西"}
CITY_ZH = {"Hoboken": "霍博肯", "Montclair": "蒙特克莱尔", "Chatham": "查塔姆", "Upper Saddle River": "上萨德尔里弗",
           "Hackensack": "哈肯萨克", "Fairfield": "费尔菲尔德", "Randolph": "伦道夫"}
DESC = {
    "en": {"index.html": "Find the cheapest climbing gym in NYC and North Jersey: day pass prices for all {n} gyms, plus rental shoes, student discounts, monthly memberships and initiation fees. Prices as listed by each gym, no ads.",
           "calendar.html": "Weekly climbing deals and community nights at NYC and New Jersey gyms: student days, BOGO passes, ladies nights, LGBTQ+ and BIPOC meetups.",
           "contact.html": "Send a correction or update for " + SITE["brand"] + ", an independent, ad-free guide to climbing gyms in NYC and New Jersey."},
    "zh": {"index.html": "对比纽约市和北新泽西全部 {n} 家岩馆：日票、含租鞋价格、学生优惠、月会员、入会费，以及月会员几次回本。价格以各岩馆标价为准，无广告。",
           "calendar.html": "纽约和新泽西岩馆每周优惠和社群活动：学生日、日票买一送一、女士夜、LGBTQ+ 和 BIPOC 聚会。",
           "contact.html": "给 " + SITE["brand_zh"] + "提交更正或更新。这是一份独立、无广告的纽约和新泽西岩馆指南。"}}
ZH_TITLES = {"index.html": SITE["home_title_zh"],
             "calendar.html": "日历 · " + SITE["brand_zh"], "contact.html": "联系我们 · " + SITE["brand_zh"]}


class Site:
    def __init__(self, src_dir, here):
        i18n = open(os.path.join(here, "i18n.js"), encoding="utf-8").read()
        pair = r'"((?:[^"\\]|\\.)*)":\s*"((?:[^"\\]|\\.)*)"'
        self.zh = {json.loads('"%s"' % a): json.loads('"%s"' % b) for a, b in re.findall(pair, i18n)}
        home = open(os.path.join(src_dir, "WallColor.dc.html"), encoding="utf-8").read()
        grab = lambda k: json.loads(re.search(r"const %s = (.*?);\n" % k, home).group(1))
        self.gyms, self.cond, self.url = grab("G"), grab("COND"), grab("URL")
        m = re.search(r"Data updated (\w{3}) (\d+), (\d{4})", home)
        self.upd = (m.group(1), int(m.group(2)), int(m.group(3)))
        self.updated = "%d-%02d-%02d" % (self.upd[2], MON[self.upd[0]], self.upd[1])

    # ---- helpers -------------------------------------------------------
    @staticmethod
    def addr(g):
        """The gym's street address (last item of its G row), split for schema.org: (full, street, city, state, zip)."""
        full = g[13] if len(g) > 13 and isinstance(g[13], str) else None
        m = re.match(r"^(.*), ([^,]+), ([A-Z]{2}) (\d{5})$", full or "")
        return (full,) + (m.groups() if m else (None, None, None, None))

    @staticmethod
    def map_url(g):
        """Same Google Maps link the page shows: name + address, as encodeURIComponent would encode it."""
        from urllib.parse import quote
        full = g[13] if len(g) > 13 and isinstance(g[13], str) else g[1]
        return "https://www.google.com/maps/search/?api=1&query=" + quote(g[0] + ", " + full, safe="-_.!~*'()")

    @staticmethod
    def geo(g):
        """Latitude and longitude: the last two items of the gym's G row, or None."""
        if len(g) > 15 and isinstance(g[14], (int, float)) and isinstance(g[15], (int, float)):
            return {"@type": "GeoCoordinates", "latitude": g[14], "longitude": g[15]}
        return None

    @staticmethod
    def payoff(g):
        """Visits that pay off a membership, as on the map card: (first month incl. initiation fee or None, every month after).
        The fee counts only when it is a number above 0; "varies" (-1) and none count as no fee."""
        mon, day, fee = g[6], g[4], g[11]
        if not mon or not day: return None, None
        r = lambda v: (lambda x: int(x) if float(x).is_integer() else x)(round(v * 10 + 1e-9) / 10)
        first = r((mon + fee) / day) if isinstance(fee, (int, float)) and fee > 0 else None
        return first, r(mon / day)

    def payoff_ld(self, g):
        first, after = self.payoff(g)
        if after is None: return {}
        props = []
        if first is not None:
            props.append({"@type": "PropertyValue", "name": "Visits to pay off a membership, first month", "value": first,
                          "description": "(monthly price + initiation fee) ÷ day pass price"})
            props.append({"@type": "PropertyValue", "name": "Visits to pay off a membership, each month after", "value": after,
                          "description": "monthly price ÷ day pass price"})
        else:
            props.append({"@type": "PropertyValue", "name": "Visits to pay off a membership, each month", "value": after,
                          "description": "monthly price ÷ day pass price"})
        return {"additionalProperty": props}

    def postal(self, g):
        full, street, city, state, zp = self.addr(g)
        a = {"@type": "PostalAddress", "addressLocality": city or g[1].rsplit(", ", 1)[0], "addressRegion": state or g[1].rsplit(", ", 1)[1], "addressCountry": "US"}
        if street: a["streetAddress"] = street
        if zp: a["postalCode"] = zp
        return a
    @staticmethod
    def page_url(lang, dst):
        return BASE + ("zh/" if lang == "zh" else "") + ("" if dst == "index.html" else dst)

    def t(self, lang, s):
        return self.zh.get(s, s) if lang == "zh" else s

    def desc(self, lang, dst):
        if dst == "students.html": return STUDENT_DESC[lang]
        return DESC[lang][dst].format(n=len(self.gyms))

    # ---- <head> extras -------------------------------------------------
    def head(self, lang, dst, title):
        en, zh = self.page_url("en", dst), self.page_url("zh", dst)
        d = H.escape(self.desc(lang, dst))
        return "\n".join([
            '<meta name="description" content="%s">' % d,
            '<link rel="canonical" href="%s">' % (zh if lang == "zh" else en),
            '<link rel="alternate" hreflang="en" href="%s">' % en,
            '<link rel="alternate" hreflang="zh-Hans" href="%s">' % zh,
            '<link rel="alternate" hreflang="x-default" href="%s">' % en,
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="%s">' % H.escape(SITE["brand"]),
            '<meta property="og:title" content="%s">' % title,
            '<meta property="og:description" content="%s">' % d,
            '<meta property="og:url" content="%s">' % (zh if lang == "zh" else en),
            '<meta property="og:locale" content="%s">' % ("zh_CN" if lang == "zh" else "en_US"),
            self.ld_json(lang, dst, title),
        ])

    def ld_json(self, lang, dst, title):
        graph = [
            {"@type": "WebSite", "@id": BASE + "#site", "name": SITE["brand"], "alternateName": [SITE["brand"] + " Climbing Gym Guide", "NYNJ Climbing Gym Guide", "岩馆指南 · 纽约新泽西"],
             "url": BASE, "inLanguage": ["en", "zh-Hans"]},
            {"@type": "WebPage", "url": self.page_url(lang, dst), "name": H.unescape(title), "description": self.desc(lang, dst),
             "inLanguage": "zh-Hans" if lang == "zh" else "en", "isPartOf": {"@id": BASE + "#site"}, "dateModified": self.updated}]
        if dst == "index.html":
            items = []
            for i, g in enumerate(self.gyms):
                city, state = g[1].rsplit(", ", 1)
                offers = []
                if g[4] is not None: offers.append({"@type": "Offer", "name": "Day pass", "price": g[4], "priceCurrency": "USD"})
                if g[3] is not None: offers.append({"@type": "Offer", "name": "Day pass with rental shoes", "price": g[3], "priceCurrency": "USD"})
                if g[5] is not None:
                    o = {"@type": "Offer", "name": "Student day pass", "price": g[5], "priceCurrency": "USD"}
                    if self.cond.get(g[0]): o["description"] = self.cond[g[0]]
                    offers.append(o)
                if g[6] is not None: offers.append({"@type": "Offer", "name": "Monthly membership", "price": g[6], "priceCurrency": "USD"})
                items.append({"@type": "ListItem", "position": i + 1, "item": {
                    "@type": "ExerciseGym", "name": g[0], "url": self.url.get(g[0]), "description": g[12],
                    "address": self.postal(g), "hasMap": self.map_url(g), **self.payoff_ld(g), **({"geo": self.geo(g)} if self.geo(g) else {}),
                    "makesOffer": offers}})
            graph.append({"@type": "ItemList", "name": "Climbing gyms in NYC and North Jersey", "numberOfItems": len(items), "itemListElement": items})
        if dst == "index.html":
            graph += self.cheapest_ld()
        if dst == "calendar.html":
            graph.append(self.events_ld())
        if dst == "students.html":
            graph.append(self.student_ld())
        s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
        return '<script type="application/ld+json">%s</script>' % s.replace("</", "<\\/")

    # ---- static gym table (home page) ------------------------------------
    def gym_table(self, lang):
        zh = lang == "zh"
        t = lambda s: self.t(lang, s)
        money = lambda v: "—" if v is None else "$" + (str(int(v)) if float(v).is_integer() else "%.2f" % v)

        def area(a):
            city, st = a.rsplit(", ", 1)
            return "%s，%s" % (self.zh.get(city, CITY_ZH.get(city, city)), STATE_ZH[st]) if zh else a

        def climb(c):
            if not zh: return c
            return self.zh.get(c) or "、".join(CLIMB_ZH.get(x, x) for x in c.split(", "))

        def fee(f):
            if f == -1: return t("Yes, varies")
            if f: return "$%s" % f
            return t("None") if f == 0 else t("None listed")

        cols = (["岩馆", "地区", "地址", "攀岩类型", "日票", "含租鞋", "学生价", "月会员", "入会费", "回本次数"] if zh else
                ["Gym", "Area", "Address", "Climbing", "Day pass", "With rental shoes", "Student", "Monthly", "Initiation fee", "Pays off"])
        rows = []
        order = sorted(self.gyms, key=lambda g: (g[2] != "NY", g[4] if g[4] is not None else 999, g[0]))
        for g in order:
            name, ar, _, first, day, stu, mon = g[:7]
            cond = self.cond.get(name) if stu is not None else None
            stu_cell = money(stu) + ("<small>%s</small>" % H.escape(t(cond)) if cond else "")
            p1, p2 = self.payoff(g)
            if p2 is None: be = "—"
            elif p1 is None: be = ("回本次数：每月 %s 次" if zh else "Pays off after: %s visits/mo") % p2
            else: be = ("首月回本：%s 次<br>之后每月回本：%s 次" if zh else "Pays off, 1st mo: %s visits<br>Pays off, after: %s visits/mo") % (p1, p2)
            rows.append('<tr><th scope="row"><a href="%s" rel="noopener">%s</a></th><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                H.escape(self.url.get(name, "#")), H.escape(name), H.escape(area(ar)), H.escape(self.addr(g)[0] or "—"), H.escape(climb(g[12])),
                money(day), money(first), stu_cell, money(mon), H.escape(fee(g[11])), be))

        priced = [g for g in self.gyms if g[4] is not None]
        def cheapest(region):
            low = min(g[4] for g in priced if g[2] == region)
            names = [g[0] for g in self.gyms if g[2] == region and g[4] == low]
            return ("、" if zh else " and ").join(names), low
        nyc, nj = cheapest("NY"), cheapest("NJ")
        n_ny = sum(g[2] == "NY" for g in self.gyms); n_nj = len(self.gyms) - n_ny
        mo, day, yr = self.upd
        if zh:
            title = "全部 %d 家岩馆价格一览" % len(self.gyms)
            intro = ("纽约市 %d 家、北新泽西 %d 家岩馆的日票、学生价和会员价格，数据更新于 %d 年 %d 月 %d 日。"
                     "纽约市日票最便宜的是 %s（$%s），新泽西日票最便宜的是 %s（$%s）。"
                     "价格以各岩馆标价为准，可能另加销售税；有入会费时，“首月回本”=（月会员价 + 入会费）÷ 日票价，“之后每月回本”= 月会员价 ÷ 日票价；没有入会费（或金额不一）时只算月会员价 ÷ 日票价。") % (
                n_ny, n_nj, yr, MON[mo], day, nyc[0], nyc[1], nj[0], nj[1])
        else:
            title = "All %d gyms at a glance" % len(self.gyms)
            intro = ("Day pass, student and membership prices for %d climbing gyms in NYC and %d in North Jersey, updated %s %d, %d. "
                     "The cheapest day pass in NYC is at %s ($%s); in New Jersey it is at %s ($%s). "
                     "Prices are as listed by each gym and sales tax may apply. Where there is an initiation fee, “Pays off, 1st mo” is (monthly price + initiation fee) ÷ day pass, and “Pays off, after” is the monthly price ÷ day pass. With no fee (or one that varies), “Pays off after” is the monthly price ÷ day pass.") % (
                n_ny, n_nj, mo, day, yr, nyc[0], nyc[1], nj[0], nj[1])
        return "\n".join([
            '<section id="all-gyms" class="gymtab%s" aria-labelledby="all-gyms-h">' % ("" if SHOW_PRICE_TABLE else " gymtab-hidden"),
            '<h2 id="all-gyms-h">%s</h2>' % H.escape(title),
            "<p>%s</p>" % H.escape(intro),
            self.cheapest_html(lang),
            '<div class="gymtab-scroll"><table>',
            "<thead><tr>%s</tr></thead>" % "".join('<th scope="col">%s</th>' % H.escape(c) for c in cols),
            "<tbody>", *rows, "</tbody></table></div>",
            "</section>"])

    # ---- sitemap / robots ------------------------------------------------
    def sitemap(self, pages):
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
        for dst in pages:
            for lang in ["en", "zh"]:
                out += ["  <url>", "    <loc>%s</loc>" % self.page_url(lang, dst), "    <lastmod>%s</lastmod>" % self.updated,
                        '    <xhtml:link rel="alternate" hreflang="en" href="%s"/>' % self.page_url("en", dst),
                        '    <xhtml:link rel="alternate" hreflang="zh-Hans" href="%s"/>' % self.page_url("zh", dst),
                        '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % self.page_url("en", dst),
                        "  </url>"]
        return "\n".join(out + ["</urlset>", ""])

    def llms(self):
        """llms.txt: a short plain-Markdown map of the site for AI assistants (https://llmstxt.org)."""
        money = lambda v: "n/a" if v is None else "$%s" % (int(v) if float(v).is_integer() else v)
        mo, day, yr = self.upd
        out = ["# %s: Climbing Gym Guide for %s" % (SITE["brand"], SITE["city_en"]), "",
               "> Independent, ad-free comparison of %d indoor climbing gyms in New York City and North New Jersey: "
               "day pass, rental shoes, student discounts, monthly memberships, initiation fees, how many visits a membership "
               "pays off after, and a weekly calendar of climbing deals and community nights. Prices are as listed by each gym "
               "(sales tax may apply), last updated %s %d, %d. Available in English and Chinese (岩馆指南 · 纽约新泽西). Formerly called the NYNJ Climbing Gym Guide." % (len(self.gyms), mo, day, yr), "",
               "No ads, no affiliate links, and gyms cannot pay to be listed. Corrections come from climbers and are checked "
               "against each gym's own website.", "",
               "## Pages", "",
               "- [Gym map and price table](%s): all gyms with day pass, student and membership prices" % BASE,
               "- [Calendar](%scalendar.html): weekly deals (student days, BOGO passes) and community nights (women, LGBTQ+, BIPOC, beginners)" % BASE,
               "- [Student discounts](%sstudents.html): every student discount in NYC and North Jersey, cheapest first, with the days and ages each applies to" % BASE,
               "- [Contact](%scontact.html): send a correction or update" % BASE,
               "- [中文版](%szh/): 同样内容的中文页面" % BASE, "",
               "## Gym prices", ""]
        for g in sorted(self.gyms, key=lambda g: (g[2] != "NY", g[4] if g[4] is not None else 999, g[0])):
            stu = money(g[5]) + (" (%s)" % self.cond[g[0]] if g[5] is not None and self.cond.get(g[0]) else "")
            out.append("- %s, %s: day pass %s, student %s, monthly %s; %s. Address: %s" % (g[0], g[1], money(g[4]), stu if g[5] is not None else "n/a", money(g[6]), g[12].lower(), self.addr(g)[0] or "not listed"))
        out += ["", "## Optional", "", "- [Full data](%sllms-full.txt): every gym's prices and every recurring event, as plain text" % BASE,
                "- [Sitemap](%ssitemap.xml)" % BASE, ""]
        return "\n".join(out)

    @staticmethod
    def robots():
        bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
                "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bytespider", "CCBot"]
        lines = ["# AI assistants and search engines are welcome to read and cite this guide."]
        for b in bots:
            lines += ["User-agent: %s" % b, "Allow: /", ""]
        lines += ["User-agent: *", "Allow: /", "", "Sitemap: %ssitemap.xml" % BASE, ""]
        return "\n".join(lines)


# ---- Calendar events (from the E array in Calendar.dc.html) --------------------------------------
# Written into calendar.html as a visually hidden list plus schema.org Event data, so crawlers that
# don't run JavaScript can still answer "which gym has a student day on Wednesday?".
EV_DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
EV_DAYS_ZH = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"]
EV_ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", -1: "last", -2: "2nd-to-last"}
EV_ORD_ZH = {1: "第 1 个", 2: "第 2 个", 3: "第 3 个", 4: "第 4 个", -1: "最后一个", -2: "倒数第 2 个"}
EV_GYM = {"GV Hoboken": "Gravity Vault Hoboken", "GV Montclair": "Gravity Vault Montclair", "GV Chatham": "Gravity Vault Chatham",
          "GV Upper Saddle River": "Gravity Vault Upper Saddle River", "Goat": "Goat Climbing Gym", "Randolph": "Randolph Climbing Center",
          "NJ Rock Gym": "New Jersey Rock Gym", "CRG Chelsea": "Central Rock Gym Chelsea", "CRG Manhattan": "Central Rock Gym Manhattan"}
EV_AUD = {"student": "Students", "women": "Women", "lgbtq": "LGBTQ+", "bipoc": "BIPOC", "everyone": "Open to all", "other": "Community", "members": "Members"}


def _load_events(self):
    if hasattr(self, "_events"): return self._events
    src = open(os.path.join(self._src_dir, "Calendar.dc.html"), encoding="utf-8").read()
    consts = dict(re.findall(r'(\w+) = "([^"]*)"', re.search(r"const MV = .*?;\n", src).group(0)))
    body = re.search(r"const E = (\[.*?\n\s*\]);", src, re.S).group(1)
    body = re.sub(r'\b(%s) \+ "([^"]*)"' % "|".join(consts), lambda m: json.dumps(consts[m.group(1)] + m.group(2)), body)
    body = re.sub(r'(?<=[,\[ ])(%s)(?=[,\]])' % "|".join(consts), lambda m: json.dumps(consts[m.group(1)]), body)
    rows = json.loads(body)
    ev = []
    for r in rows:
        gym, region, name, dow, weeks, start, end, price, aud, url = r[:10]
        ev.append({"gym": EV_GYM.get(gym, gym), "region": region, "name": name, "dow": dow, "weeks": weeks,
                   "start": start, "end": end, "price": price, "aud": aud, "url": url, "note": r[10] if len(r) > 10 else None})
    self._events = ev
    return ev


def _ev_when(e, zh):
    hm = lambda h: "%d:%02d%s" % ((int(h) - 1) % 12 + 1, round((h % 1) * 60), "am" if h < 12 else "pm") if h is not None else None
    if zh:
        day = "每" + EV_DAYS_ZH[e["dow"]] if not e["weeks"] else "每月" + "、".join(EV_ORD_ZH[w].replace(" 个", "") for w in e["weeks"]) + " 个" + EV_DAYS_ZH[e["dow"]]
    else:
        day = "Every " + EV_DAYS[e["dow"]] if not e["weeks"] else "The " + " & ".join(EV_ORD[w] for w in e["weeks"]) + " " + EV_DAYS[e["dow"]] + " of each month"
    if e["start"] is not None and e["end"] is not None and not e["note"]:
        return ("%s，%s–%s" if zh else "%s, %s–%s") % (day, hm(e["start"]), hm(e["end"]))
    if e["note"]:
        return ("%s，%s" if zh else "%s, %s") % (day, e["note"][0].lower() + e["note"][1:] if not zh else {"From 4pm": "4pm 起", "Time not listed": "时间未列出"}.get(e["note"], e["note"]))
    return day + ("，全天" if zh else ", all day")


def _events_section(self, lang):
    zh = lang == "zh"
    t = lambda s: self.t(lang, s)
    E = H.escape
    ev = sorted(self._load_events(), key=lambda e: ((e["dow"] - 1) % 7, e["start"] or 0, e["gym"]))
    out = ['<section id="all-events" class="gymtab gymtab-hidden" aria-labelledby="all-events-h">',
           '<h2 id="all-events-h">%s</h2>' % ("纽约和新泽西岩馆每周优惠和社群活动" if zh else "Weekly climbing deals and community nights in NYC & New Jersey"),
           "<p>%s</p>" % E(("共 %d 个固定活动，按星期排列。价格和时间以岩馆官网为准，出发前请再确认。" % len(ev)) if zh else
                           ("%d recurring deals and community nights, by day of the week. Times and prices are as each gym lists them; check before you go." % len(ev)))]
    for d in [1, 2, 3, 4, 5, 6, 0]:
        day_ev = [e for e in ev if e["dow"] == d]
        if not day_ev: continue
        out.append("<h3>%s</h3><ul>" % (EV_DAYS_ZH[d] if zh else EV_DAYS[d]))
        for e in day_ev:
            aud = EV_AUD[e["aud"]]
            fmt = '<li><a href="%s" rel="noopener">%s</a>：%s。%s。价格：%s。面向：%s。</li>' if zh else \
                  '<li><a href="%s" rel="noopener">%s</a>: %s. %s. Price: %s. For: %s.</li>'
            out.append(fmt % (E(e["url"]), E(e["gym"]), E(t(e["name"])), E(_ev_when(e, zh)), E(t(e["price"])), E(t(aud))))
        out.append("</ul>")
    out.append("</section>")
    return "\n".join(out)


def _events_ld(self):
    items = []
    for i, e in enumerate(self._load_events()):
        g = next((x for x in self.gyms if x[0] == e["gym"]), None)
        sched = {"@type": "Schedule", "repeatFrequency": "P1W" if not e["weeks"] else "P1M",
                 "byDay": "https://schema.org/" + EV_DAYS[e["dow"]], "scheduleTimezone": "America/New_York"}
        if e["weeks"]: sched["byMonthWeek"] = e["weeks"][0] if len(e["weeks"]) == 1 else e["weeks"]
        if e["start"] is not None: sched["startTime"] = "%02d:%02d:00" % (int(e["start"]), round(e["start"] % 1 * 60))
        if e["end"] is not None: sched["endTime"] = "%02d:%02d:00" % (int(e["end"]), round(e["end"] % 1 * 60))
        loc = {"@type": "Place", "name": e["gym"], "address": self.postal(g) if g else {"@type": "PostalAddress", "addressRegion": e["region"], "addressCountry": "US"}}
        if g: loc["hasMap"] = self.map_url(g)
        if g and self.geo(g): loc["geo"] = self.geo(g)
        items.append({"@type": "ListItem", "position": i + 1, "item": {
            "@type": "Event", "name": "%s at %s" % (e["name"], e["gym"]), "url": e["url"], "eventSchedule": sched,
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": loc,
            "audience": {"@type": "Audience", "audienceType": EV_AUD[e["aud"]]},
            "offers": {"@type": "Offer", "description": e["price"], "url": e["url"]}}})
    return {"@type": "ItemList", "name": "Recurring climbing gym deals and community nights in NYC and New Jersey",
            "numberOfItems": len(items), "itemListElement": items}


def _llms_full(self):
    money = lambda v: "not listed" if v is None else "$%s" % (int(v) if float(v).is_integer() else v)
    def fee(f): return "varies" if f == -1 else ("$%s" % f if f else ("none" if f == 0 else "not listed"))
    mo, day, yr = self.upd
    out = ["# %s: full data" % SITE["brand"], "",
           "> Every price and recurring event on " + SITE["brand"] + " (%s), as plain text. Prices are as listed by each gym "
           "(sales tax may apply), last checked %s %d, %d. A short version is at %sllms.txt." % (BASE, mo, day, yr, BASE), "",
           "Independent and ad-free: no affiliate links, and gyms cannot pay to be listed. Each gym links to its own pricing page, "
           "which is the source for its numbers.", "", "## Gyms", ""]
    for g in sorted(self.gyms, key=lambda g: (g[2] != "NY", g[0])):
        cond = self.cond.get(g[0])
        out += ["### %s" % g[0], "",
                "- Area: %s" % g[1],
                "- Address: %s" % (self.addr(g)[0] or "not listed"),
                "- Coordinates: %s" % ("%s, %s" % (g[14], g[15]) if self.geo(g) else "not listed"),
                "- Climbing: %s" % g[12],
                "- Day pass: %s; with rental shoes: %s" % (money(g[4]), money(g[3])),
                "- Student price: %s" % (money(g[5]) + (" (%s)" % cond if cond and g[5] is not None else "") if g[5] is not None else "none listed"),
                "- Monthly membership: %s; initiation fee: %s" % (money(g[6]), fee(g[11])),
                "- Membership pays off: %s" % (lambda f, a: "n/a" if a is None else (
                    "after %s visits a month (monthly price ÷ day pass)" % a if f is None else
                    "first month after %s visits ((monthly price + initiation fee) ÷ day pass), then %s visits a month (monthly price ÷ day pass)" % (f, a)))(*self.payoff(g)),
                "- Membership access: %s" % g[8],
                "- Source: %s" % self.url.get(g[0], "n/a"), ""]
    out += ["## Recurring deals and community nights", ""]
    for d in [1, 2, 3, 4, 5, 6, 0]:
        day_ev = [e for e in self._load_events() if e["dow"] == d]
        if not day_ev: continue
        out += ["### %s" % EV_DAYS[d], ""]
        for e in sorted(day_ev, key=lambda e: (e["start"] or 0, e["gym"])):
            out.append("- %s, %s: %s. %s. Price: %s. For: %s. Source: %s" % (
                e["name"], e["gym"], _ev_when(e, False), "NYC" if e["region"] == "NY" else "New Jersey", e["price"], EV_AUD[e["aud"]], e["url"]))
        out.append("")
    return "\n".join(out)


def _site_init_wrap(orig):
    def init(self, src_dir, here):
        orig(self, src_dir, here)
        self._src_dir = src_dir
    return init


Site.__init__ = _site_init_wrap(Site.__init__)
Site._load_events = _load_events
Site.events_section = _events_section
Site.events_ld = _events_ld
Site.llms_full = _llms_full

# ---- Student prices page (students.html, zh/students.html) -------------------
# Built straight from the gym data (day passes) and STUDENT_MONTHLY (monthly memberships). Linked from the navigation.
STUDENT_PAGE = "students.html"
STUDENT_TITLES = {"en": "Climbing gym student discounts in NYC & New Jersey (2026) · " + SITE["brand"],
                  "zh": "纽约和新泽西攀岩馆学生优惠一览（2026）· " + SITE["brand_zh"]}
STUDENT_DESC = {"en": "Every climbing gym student discount in NYC and North Jersey, cheapest first: price, regular day pass, savings, and which days or ages it applies to.",
                "zh": "纽约市和北新泽西所有岩馆的学生优惠，从便宜到贵：学生价、普通日票、能省多少，以及限哪天、限什么人。"}
WEEKDAY_ZH = {"Monday": "周一", "Tuesday": "周二", "Wednesday": "周三", "Thursday": "周四", "Friday": "周五", "Saturday": "周六",
              "Sunday": "周日", "Weekdays before 5pm": "工作日 5pm 前"}



# Student and youth monthly memberships. Not part of the G array: checked by hand on each gym's own website on Dec 14, 2026 (Central Rock Gym: Dec 29, 2026).
# (name, url, area EN, area ZH, student monthly, regular monthly, who qualifies EN, who qualifies ZH)
STUDENT_MONTHLY = [
    ("Randolph Climbing Center", "https://randolphclimbingcenter.com/", "Randolph, NJ", "新泽西 Randolph", 60, 65,
     "Students or military. No commitment", "学生或军人，无合约"),
    ("Brooklyn Uprising (BK UP)", "https://www.bkup.nyc/student-pricing", "Brooklyn, NY", "纽约布鲁克林", 80, 135,
     "College or grad students. Verify with a .edu email or student ID, then every 12 months", "大学生或研究生，用 .edu 邮箱或学生证验证，每 12 个月重新验证"),
    ("Goat Climbing Gym", "https://goatclimbinggym.com/plan-a-visit/pricing/", "Hackensack, NJ", "新泽西 Hackensack", 80, 87,
     "Age-based: under 23 (also 65+, emergency workers, veterans). 2-month minimum, $35 initiation fee", "按年龄：23 岁以下（65 岁以上、急救人员、退伍军人也适用）。至少 2 个月，入会费 $35"),
    ("Gravity Vault Chatham, Montclair, Upper Saddle River", "https://gravityvault.com/locations/chatham-nj/pricing", "NJ", "新泽西", 85, 89,
     "Age-based: 20 & under. 1 to 12 month contract", "按年龄：20 岁及以下，合约 1 至 12 个月"),
    ("Movement Harlem", "https://movementgyms.com/harlem/", "Manhattan, NY", "纽约曼哈顿", 89, 125,
     "Full-time college or grad students (also under 18). Proof within 21 days, then every year. $49 initiation fee. Rate follows your home gym: climb more often at Gowanus or LIC and it moves to $125", "全日制本科生或研究生（以及 18 岁以下）。21 天内交证明，每年复核。入会费 $49。主场按到访最多的店算，常去 Gowanus 或 LIC 会变成 $125"),
    ("Gravity Vault Hoboken", "https://gravityvault.com/locations/hoboken-nj/pricing", "Hoboken, NJ", "新泽西 Hoboken", 90, 95,
     "Age-based: 20 & under. 1 to 12 month contract", "按年龄：20 岁及以下，合约 1 至 12 个月"),
    ("Bouldering Project Brooklyn", "https://boulderingproject.com/gowanus-pricing-membership/", "Brooklyn, NY", "纽约布鲁克林", 99, 120,
     "Age-based: 14 to 20. $80 activation fee. A separate student rate exists but its price is not listed", "按年龄：14–20 岁，激活费 $80。另有学生优惠，但官网没写金额"),
    ("VITAL West Harlem & Upper East Side", "https://vitalclimbinggym.com/wh-ues", "Manhattan, NY", "纽约曼哈顿", 100, 125,
     "High school, college or grad students, with a current class schedule. Sign up at the desk. At least half your visits must be at West Harlem or Upper East Side",
     "高中生、本科生、研究生，需带当前课表，在前台办理。至少一半到访在 West Harlem 或 Upper East Side"),
    ("Central Rock Gym Manhattan & Chelsea", "https://centralrockgym.com/membership/", "Manhattan, NY", "纽约曼哈顿", 105, 140,
     "College students with valid current registration, or ages 22 & under (also 65+, military, veterans, EMTs, NYPD, FDNY, DOE)", "在读大学生（需有效注册证明），或 22 岁及以下（65 岁以上、军人、退伍军人、急救人员、NYPD、FDNY、DOE 也适用）"),
    ("Brooklyn Boulders Queensbridge", "https://qb.brooklynboulders.com/products/student-monthly-membership", "Queens, NY", "纽约皇后区", 115, 125,
     "Students verified online. Re-verify every 6 months. $49 activation fee", "在线验证学生身份，每 6 个月重新验证，激活费 $49"),
    ("MetroRock Bushwick", "https://bushwick.metrorock.com/membership", "Brooklyn, NY", "纽约布鲁克林", 115, 130,
     "Students, teachers, military, first responders, healthcare workers. 3-month commitment, $49 initiation fee", "学生、教师、军人、急救人员、医护人员。至少 3 个月，入会费 $49"),
    ("Movement Gowanus", "https://movementgyms.com/gowanus/", "Brooklyn, NY", "纽约布鲁克林", 125, 149, "Full-time college or grad students (also under 18). Proof within 21 days, then every year. $49 initiation fee", "全日制本科生或研究生（以及 18 岁以下）。21 天内交证明，每年复核。入会费 $49"),
    ("Movement LIC", "https://movementgyms.com/lic/", "Queens, NY", "纽约皇后区", 125, 149, "Full-time college or grad students (also under 18). Proof within 21 days, then every year. $49 initiation fee", "全日制本科生或研究生（以及 18 岁以下）。21 天内交证明，每年复核。入会费 $49"),
]
# Gyms in G that a STUDENT_MONTHLY row covers: they have a student discount even without a student day pass,
# so they stay off the "no student discount" list.
STUDENT_MONTHLY_GYMS = {"VITAL West Harlem", "VITAL Upper East Side"}

STUDENT_SHARE_ICON = ('<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                      'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3"></path><path d="M7 8l5-5 5 5"></path>'
                      '<path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"></path></svg>')
def _share_html(share, title, copy, close):
    return ('<button type="button" class="sp-share" data-sp-share aria-expanded="false">%s%s</button>\n'
            '<div class="sp-sharebox sharebox" role="dialog" aria-label="%s" hidden>'
            '<div class="sp-sb-top"><b>%s</b><button type="button" data-sp-close aria-label="%s">&times;</button></div>'
            '<div class="sp-sb-url"><span data-sp-url></span><button type="button" data-sp-copy data-l="%s">%s</button></div>'
            '<div class="sp-sb-sites"><a data-share="reddit" target="_blank" rel="noopener">Reddit</a><a data-share="x" target="_blank" rel="noopener">X</a>'
            '<a data-share="facebook" target="_blank" rel="noopener">Facebook</a><a data-share="whatsapp" target="_blank" rel="noopener">WhatsApp</a></div></div>'
            ) % (STUDENT_SHARE_ICON, share, title, title, close, copy, copy)
STUDENT_SHARE_HTML = {"en": _share_html("Share", "Share this guide", "Copy link", "Close"),
                      "zh": _share_html("分享", "分享这份指南", "复制链接", "关闭")}
STUDENT_SHARE_JS = r"""<script>
(function(){var b=document.querySelector("[data-sp-share]"),box=document.querySelector(".sp-sharebox");if(!b||!box)return;
var u=location.origin+location.pathname,t=document.title,e=encodeURIComponent,touch=window.matchMedia&&window.matchMedia("(pointer: coarse)").matches;
function count(w){if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({path:"share-"+w,title:"Shared: "+w,event:true})}
var hr={reddit:"https://www.reddit.com/submit?url="+e(u)+"&title="+e(t),x:"https://twitter.com/intent/tweet?url="+e(u)+"&text="+e(t),
facebook:"https://www.facebook.com/sharer/sharer.php?u="+e(u),whatsapp:"https://wa.me/?text="+e(t)+"%20"+e(u)};
box.querySelector("[data-sp-url]").textContent=u.replace(/^https?:\/\//,"");
[].forEach.call(box.querySelectorAll("[data-share]"),function(a){a.href=hr[a.getAttribute("data-share")];a.addEventListener("click",function(){count(a.getAttribute("data-share"))})});
function set(o){box.hidden=!o;b.setAttribute("aria-expanded",o?"true":"false")}
b.addEventListener("click",function(){if(box.hidden&&touch&&navigator.share){navigator.share({title:t,url:u}).then(function(){count("phone")}).catch(function(){});return}set(box.hidden)});
box.querySelector("[data-sp-close]").addEventListener("click",function(){set(false)});
var c=box.querySelector("[data-sp-copy]");c.addEventListener("click",function(){var d=function(){c.textContent=document.documentElement.lang==="zh-Hans"?"已复制！":"Copied!";count("copy");setTimeout(function(){c.textContent=c.getAttribute("data-l")},1800)};
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(d,d);else d()});
document.addEventListener("click",function(ev){if(!box.hidden&&!ev.target.closest(".sp-sharebox")&&!ev.target.closest("[data-sp-share]"))set(false)});
document.addEventListener("keydown",function(ev){if(!box.hidden&&ev.key==="Escape")set(false)});})();
</script>
""" 

def _student_page(self, lang):
    zh = lang == "zh"
    t = lambda s: self.t(lang, s)
    E = H.escape
    P = "../" if zh else ""
    st = sorted([g for g in self.gyms if g[5] is not None], key=lambda g: (g[5], g[0]))
    none = [g[0] for g in self.gyms if g[5] is None and g[0] not in STUDENT_MONTHLY_GYMS]
    n_disc = len(self.gyms) - len(none)  # gyms with a student day pass, or a student monthly membership in STUDENT_MONTHLY
    by = {g[0]: g for g in self.gyms}
    mo, day, yr = self.upd
    rng = lambda xs: "$%d" % min(xs) if min(xs) == max(xs) else "$%d–%d" % (min(xs), max(xs))
    nyc = [g[5] for g in st if g[2] == "NY"]
    cheapest = st[0]
    # Weekday rows come from the student conditions, so they follow the data.
    def with_cond(*keys):
        return [g for g in st if any(k in (self.cond.get(g[0]) or "") for k in keys)]
    groups = [("Monday", with_cond("Monday")), ("Tuesday", with_cond("Tuesday")), ("Wednesday", with_cond("Wednesday")),
              ("Thursday", with_cond("Thursday")), ("Friday", []), ("Saturday", []), ("Sunday", []),
              ("Weekdays before 5pm", with_cond("Weekdays before 5pm"))]
    # Weekly student events on the calendar (E array) that the gym's student terms don't already cover, e.g. MetroRock's
    # Friday Education Night. Shown as "gym, event · price".
    extra = {}
    for e in self._student_events():
        extra.setdefault(EV_DAYS[e["dow"]], []).append(e)
    rows = []
    for g in st:
        cond = self.cond.get(g[0])
        cond = t(cond) if cond else ("条件未列出，请到前台询问" if zh else "Terms not listed. Ask at the desk")
        city, s_ = g[1].rsplit(", ", 1)
        area = "%s，%s" % (self.zh.get(city, CITY_ZH.get(city, city)), STATE_ZH[s_]) if zh else g[1]
        rows.append('<tr><th scope="row"><a href="%s" rel="noopener">%s</a></th><td>%s</td><td class="big">$%d</td><td>$%d</td><td>%d%%</td><td>%s</td></tr>' % (
            E(self.url.get(g[0], "#")), E(g[0]), E(area), g[5], g[4], round(100.0 * (g[4] - g[5]) / g[4]), E(cond)))
    mrows = []
    for n, u, ae, az, s_, r_, ce, cz in STUDENT_MONTHLY:
        mrows.append('<tr><th scope="row"><a href="%s" rel="noopener">%s</a></th><td>%s</td><td class="big">$%d</td><td>$%d</td><td>%d%%</td><td>%s</td></tr>' % (
            E(u), E(n), E(az if zh else ae), s_, r_, round(100.0 * (r_ - s_) / r_), E(cz if zh else ce)))
    day_rows = []
    for label, gs in groups:
        parts = []
        if gs: parts.append("%s · %s" % (("、" if zh else ", ").join(g[0] for g in gs), rng([g[5] for g in gs])))
        for e in extra.get(label, []):
            parts.append(("%s %s · %s" if zh else "%s, %s · %s") % (e["gym"], t(e["name"]), t(e["price"])))
        if not parts: continue
        day_rows.append('<div class="sp-day"><b>%s</b><span>%s</span></div>' % (E(WEEKDAY_ZH[label] if zh else label), E(("；" if zh else "; ").join(parts))))
    if zh:
        h1 = "纽约和新泽西攀岩馆学生优惠一览（2026）"
        upd = "数据更新于 %d 年 %d 月 %d 日 · 价格来自各岩馆官网" % (yr, MON[mo], day)
        short = ("<b>简单说：</b>%d 家岩馆里有 %d 家列出了学生优惠或按年龄的优惠。最便宜的是 New Jersey Rock Gym，周一 $12；Gravity Vault 周三 $14–15。"
                 "纽约市的学生日票在 %s 之间，而且大多有条件：Movement 只限工作日 5pm 前，Bouldering Project 限 14–20 岁或经验证的学生。"
                 "VITAL 和 GP81 都没有学生日票。") % (len(self.gyms), n_disc, rng(nyc))
        h_tab, h_days, h_none = "所有学生优惠，从便宜到贵", "按星期几找学生日", "没有列出学生优惠的岩馆"
        cols = ["岩馆", "地区", "学生日票", "普通日票", "省下", "限哪天、限什么人"]
        note = "价格以各岩馆标价为准，可能另加销售税。记得带学生证，出发前请查看岩馆官网。"
        none_p = "%s。其中一些岩馆有其他优惠，可以在日历页查看。" % E("、".join(none))
        h_mon = "学生月会员，从便宜到贵"
        mcols = ["岩馆", "地区", "学生月费", "普通月费", "省下", "谁能用"]
        mnote = "价格以各岩馆 2026 年 12 月 14 日官网标价为准（Central Rock Gym 为 12 月 29 日），可能另加销售税。“省下”是和该岩馆普通月费相比。"
        mp1 = "<b>有学生优惠，但官网没写金额：</b>Method Climbing（全日制学生）。请向岩馆询问当前价格。"
        mp2 = "<b>没有列出学生月会员优惠：</b>VITAL Brooklyn 和 Lower East Side、GP81 和 New Jersey Rock Gym。"
        links = '<a href="index.html">在地图上对比全部岩馆</a> · <a href="calendar.html">查看本周优惠日历</a>'
    else:
        h1 = "Climbing gym student discounts in NYC &amp; New Jersey (2026)"
        upd = "Data updated %s %d, %d · Prices from each gym's own website" % (mo, day, yr)
        short = ("<b>In short:</b> %d of %d gyms list a student or age-based discount. The cheapest is New Jersey Rock Gym at $12 on Mondays, "
                 "and Gravity Vault charges $14–15 on Wednesdays. In NYC, student day passes run %s, and most come with conditions: "
                 "Movement's only applies on weekdays before 5pm, and Bouldering Project's is for ages 14–20 or verified students. "
                 "No VITAL or GP81 location has a student day pass.") % (n_disc, len(self.gyms), rng(nyc))
        h_tab, h_days, h_none = "Every student discount, cheapest first", "Student days by weekday", "No student discount listed"
        cols = ["Gym", "Area", "Student day pass", "Regular day pass", "You save", "When and who"]
        note = "Prices as listed by each gym; sales tax may apply. Bring a student ID, and check the gym's page before you go."
        none_p = "%s. Some of them run other deals, which show up on the calendar." % E(", ".join(none))
        h_mon = "Student monthly memberships, cheapest first"
        mcols = ["Gym", "Area", "Student monthly", "Regular monthly", "You save", "Who qualifies"]
        mnote = "Prices as listed by each gym on Dec 14, 2026 (Central Rock Gym: Dec 29); sales tax may apply. \"You save\" compares with the gym's regular monthly price."
        mp1 = "<b>Student discount offered, price not listed:</b> Method Climbing (full-time students). Ask the gym for the current rate."
        mp2 = "<b>No student monthly discount listed:</b> VITAL Brooklyn and Lower East Side, GP81 and New Jersey Rock Gym."
        links = '<a href="index.html">Compare every gym on the map</a> · <a href="calendar.html">See this week\'s deals</a>'
    title = STUDENT_TITLES[lang]
    toggle = ("../" if zh else "zh/") + STUDENT_PAGE
    head = self.head(lang, STUDENT_PAGE, H.escape(title))
    page = """<!doctype html>
<html lang="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
%s
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anybody:wdth,wght@50..150,100..900&amp;family=Atkinson+Hyperlegible:wght@400;700&amp;display=swap">
<link rel="stylesheet" href="%ssite.css?v={V}">
<script src="%si18n.js?v={V}"></script>
<script src="%sanalytics.js?v={V}"></script>
</head>
<body class="sp">
<header class="sp-hd">
<span class="sp-brand">%s</span>
<nav><a href="index.html">%s</a><a href="students.html" aria-current="page">%s</a><a href="calendar.html">%s</a></nav>
<a class="sp-contact" href="contact.html">%s</a>
@@SHARE@@
<a class="sp-lang" href="%s" hreflang="%s" data-lang-toggle>%s</a>
</header>
<main class="sp-main">
<h1>%s</h1>
<p class="sp-upd"><span aria-hidden="true"></span>%s</p>
<p class="sp-short">%s</p>
<section><h2>%s</h2>
<div class="sp-scroll"><table>
<thead><tr>%s</tr></thead>
<tbody>
%s
</tbody></table></div>
<p class="sp-note">%s</p></section>
<section><h2>%s</h2>
<div class="sp-scroll"><table>
<thead><tr>%s</tr></thead>
<tbody>
%s
</tbody></table></div>
<p class="sp-note">%s</p><p class="sp-mp">%s</p><p class="sp-mp">%s</p></section>
<section><h2>%s</h2>%s</section>
<section><h2>%s</h2><p>%s</p></section>
<p class="sp-links">%s</p>
</main>
</body>
</html>
""" % ("zh-Hans" if zh else "en", E(title), head, P, P, P,
       (SITE["brand_zh"] if zh else SITE["brand"]) + '<span class="brand-sub">%s</span>' % (SITE["city_zh"] if zh else SITE["city_en"].replace("&", "&amp;")), "地图" if zh else "Map", "学生优惠" if zh else "Student discounts", "日历" if zh else "Calendar",
       "联系我们" if zh else "Contact", toggle, "en" if zh else "zh-Hans", "EN" if zh else "中文",
       h1, E(upd), short, E(h_tab), "".join('<th scope="col">%s</th>' % E(c) for c in cols), "\n".join(rows), E(note),
       E(h_mon), "".join('<th scope="col">%s</th>' % E(c) for c in mcols), "\n".join(mrows), E(mnote), mp1, mp2,
       E(h_days), "".join(day_rows), E(h_none), none_p, links)
    return page.replace("@@SHARE@@", STUDENT_SHARE_HTML[lang]).replace("</body>", STUDENT_SHARE_JS + "</body>")


Site.student_page = _student_page


def _student_ld(self):
    """schema.org Offers for every student day pass (from G) and student monthly membership (from STUDENT_MONTHLY)."""
    by = {g[0]: g for g in self.gyms}
    def seller(name):
        g = by.get(name)
        o = {"@type": "ExerciseGym", "name": name}
        if g:
            o["address"] = self.postal(g)
            if self.geo(g): o["geo"] = self.geo(g)
        return o
    items = []
    for g in sorted([g for g in self.gyms if g[5] is not None], key=lambda g: (g[5], g[0])):
        o = {"@type": "Offer", "name": "Student day pass", "price": g[5], "priceCurrency": "USD",
             "url": self.url.get(g[0]), "offeredBy": seller(g[0]),
             "description": "Regular day pass $%s. %s" % (g[4], self.cond.get(g[0]) or "Terms not listed")}
        items.append(o)
    for n, u, ae, az, s_, r_, ce, cz in STUDENT_MONTHLY:
        items.append({"@type": "Offer", "name": "Student or youth monthly membership", "price": s_, "priceCurrency": "USD",
                      "url": u, "offeredBy": seller(n), "description": "Regular monthly $%s. %s" % (r_, ce)})
    return {"@type": "ItemList", "name": "Climbing gym student discounts in NYC and North Jersey", "numberOfItems": len(items),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": o} for i, o in enumerate(items)]}


def _llms_full_with_students(orig):
    def full(self):
        out = [orig(self).rstrip("\n"), "", "## Student and youth monthly memberships", "",
               "Checked by hand on each gym's own website. Day-pass student prices are listed under each gym above.", ""]
        for n, u, ae, az, s_, r_, ce, cz in STUDENT_MONTHLY:
            out.append("- %s (%s): $%d a month, regular $%d. %s. Source: %s" % (n, ae, s_, r_, ce, u))
        return "\n".join(out) + "\n"
    return full


Site.student_ld = _student_ld
Site.llms_full = _llms_full_with_students(Site.llms_full)


# Facts about a calendar student event that the E array has no field for. Source and date go with each.
STUDENT_EVENT_NOTES = {
    ("MetroRock Bushwick", "Education Night (students + teachers)"):
        "Rental shoes and harness are $6 each on other days, so a student pays $27 + $12 for gear then "
        "(bushwick.metrorock.com/bushwick-rates, checked Dec 25, 2026).",
}


def _student_events(self):
    """Weekly student events on the calendar that a gym's student terms don't already cover."""
    out = []
    for e in self._load_events():
        if e["aud"] == "student" and not e["weeks"] and EV_DAYS[e["dow"]] not in (self.cond.get(e["gym"]) or ""):
            out.append(e)
    return out


def _with_event_offers(orig):
    def ld(self):
        d = orig(self)
        by = {g[0]: g for g in self.gyms}
        for e in self._student_events():
            g = by.get(e["gym"])
            m = re.match(r"\$(\d+)", e["price"])
            o = {"@type": "Offer", "name": "%s day pass" % e["name"], "priceCurrency": "USD", "url": e["url"],
                 "offeredBy": {"@type": "ExerciseGym", "name": e["gym"], **({"address": self.postal(g)} if g else {})},
                 "description": "Every %s, %s. %s%s" % (EV_DAYS[e["dow"]], e["price"], (e["note"] or "") + ". " if e["note"] else "",
                                                       STUDENT_EVENT_NOTES.get((e["gym"], e["name"]), ""))}
            if m: o["price"] = int(m.group(1))
            d["itemListElement"].append({"@type": "ListItem", "position": len(d["itemListElement"]) + 1, "item": o})
        d["numberOfItems"] = len(d["itemListElement"])
        return d
    return ld


def _llms_full_with_events(orig):
    def full(self):
        out = [orig(self).rstrip("\n"), "", "## Weekly student nights", ""]
        for e in self._student_events():
            out.append("- %s, %s: every %s, %s. %s%sSource: %s" % (e["gym"], e["name"], EV_DAYS[e["dow"]], e["price"],
                       e["note"] + ". " if e["note"] else "", STUDENT_EVENT_NOTES.get((e["gym"], e["name"]), "") + " ", e["url"]))
        return "\n".join(out) + "\n"
    return full


Site._student_events = _student_events
Site.student_ld = _with_event_offers(Site.student_ld)
Site.llms_full = _llms_full_with_events(Site.llms_full)


# ---- "Cheapest day pass in NYC / North Jersey" (home page) ---------------------------------------
# The page draws this in the browser (WallColor.dc.html, cheapRows). Same rule here for crawlers:
# per region, regular day pass from low to high, ties by gym name, top 3, each linking to its gym page.
CHEAP_REGIONS = [("NY", "NYC", "纽约市"), ("NJ", "North Jersey", "北新泽西")]


def _gym_page(name):
    return "gyms/" + re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", name.lower())) + ".html"


def _cheapest(self, region, n=3):
    return sorted([g for g in self.gyms if g[2] == region and g[4] is not None], key=lambda g: (g[4], g[0]))[:n]


def _cheapest_html(self, lang):
    zh = lang == "zh"
    out = []
    for code, en, zname in CHEAP_REGIONS:
        out.append("<h3>%s</h3><ol>" % H.escape(("最便宜的日票：" + zname) if zh else ("Cheapest day pass in " + en)))
        for g in self._cheapest(code):
            out.append('<li><a href="%s">%s</a>：%s，$%s</li>' % (_gym_page(g[0]), H.escape(g[0]), H.escape(g[1]), g[4]) if zh else
                       '<li><a href="%s">%s</a>, %s: $%s</li>' % (_gym_page(g[0]), H.escape(g[0]), H.escape(g[1]), g[4]))
        out.append("</ol>")
    return "\n".join(out)


def _cheapest_ld(self):
    lists = []
    for code, en, zname in CHEAP_REGIONS:
        items = []
        for i, g in enumerate(self._cheapest(code)):
            items.append({"@type": "ListItem", "position": i + 1, "url": BASE + _gym_page(g[0]), "item": {
                "@type": "ExerciseGym", "name": g[0], "url": BASE + _gym_page(g[0]), "address": self.postal(g),
                "makesOffer": {"@type": "Offer", "name": "Day pass", "price": g[4], "priceCurrency": "USD"}}})
        lists.append({"@type": "ItemList", "name": "Cheapest climbing gym day passes in " + en,
                      "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(items), "itemListElement": items})
    return lists


Site._cheapest = _cheapest
Site.cheapest_html = _cheapest_html
Site.cheapest_ld = _cheapest_ld
