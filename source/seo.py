"""Crawler-friendly extras for the build: a static gym table, meta tags, structured data, sitemap and robots.txt.

AI crawlers and many search bots do not run JavaScript, so everything they should be able to quote
(the gym prices) is also written into the HTML here, in English and in Chinese.
"""
import re, os, json, html as H

BASE = "https://chudy-rolling.github.io/nynj-climbing-gym-guide/"
# The price table under the map stays in the HTML for search engines and AI assistants either way.
# False hides it from visitors (owner hasn't approved showing it yet); set True once it's confirmed in the design canvas.
SHOW_PRICE_TABLE = False
# IndexNow (Bing, Yandex and others): the key is public by design; it only proves the pings come from this site.
INDEXNOW_KEY = "5d16a326d1ccaadd884f2f2650ad50b0"
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
CLIMB_ZH = {"Bouldering": "抱石", "top rope": "顶绳", "lead": "先锋", "auto belay": "自动保护", "roped climbing": "绳索攀岩", "Top rope": "顶绳"}
STATE_ZH = {"NY": "纽约", "NJ": "新泽西"}
CITY_ZH = {"Hoboken": "霍博肯", "Montclair": "蒙特克莱尔", "Chatham": "查塔姆", "Upper Saddle River": "上萨德尔里弗",
           "Hackensack": "哈肯萨克", "Fairfield": "费尔菲尔德", "Randolph": "伦道夫"}
DESC = {
    "en": {"index.html": "Compare all {n} climbing gyms in NYC and North Jersey: day pass, rental shoes, student prices, monthly memberships, initiation fees and how many visits a membership pays off after. Prices as listed by each gym, no ads.",
           "calendar.html": "Weekly climbing deals and community nights at NYC and New Jersey gyms: student days, BOGO passes, ladies nights, LGBTQ+ and BIPOC meetups.",
           "contact.html": "Send a correction or update for the NYNJ Climbing Gym Guide, an independent, ad-free guide to climbing gyms in NYC and New Jersey."},
    "zh": {"index.html": "对比纽约市和北新泽西全部 {n} 家岩馆：日票、含租鞋价格、学生价、月会员、入会费，以及月会员几次回本。价格以各岩馆标价为准，无广告。",
           "calendar.html": "纽约和新泽西岩馆每周优惠和社群活动：学生日、日票买一送一、女士夜、LGBTQ+ 和 BIPOC 聚会。",
           "contact.html": "给纽约新泽西岩馆指南提交更正或更新。这是一份独立、无广告的纽约和新泽西岩馆指南。"}}
ZH_TITLES = {"index.html": "纽约新泽西岩馆指南 · 找到适合你的纽约和新泽西岩馆",
             "calendar.html": "日历 · 纽约新泽西岩馆指南", "contact.html": "联系我们 · 纽约新泽西岩馆指南"}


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
            '<meta property="og:site_name" content="NYNJ Climbing Gym Guide">',
            '<meta property="og:title" content="%s">' % title,
            '<meta property="og:description" content="%s">' % d,
            '<meta property="og:url" content="%s">' % (zh if lang == "zh" else en),
            '<meta property="og:locale" content="%s">' % ("zh_CN" if lang == "zh" else "en_US"),
            self.ld_json(lang, dst, title),
        ])

    def ld_json(self, lang, dst, title):
        graph = [
            {"@type": "WebSite", "@id": BASE + "#site", "name": "NYNJ Climbing Gym Guide", "alternateName": "纽约新泽西岩馆指南",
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
                    "address": self.postal(g), "hasMap": self.map_url(g), **({"geo": self.geo(g)} if self.geo(g) else {}),
                    "makesOffer": offers}})
            graph.append({"@type": "ItemList", "name": "Climbing gyms in NYC and North Jersey", "numberOfItems": len(items), "itemListElement": items})
        if dst == "calendar.html":
            graph.append(self.events_ld())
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

        cols = (["岩馆", "地区", "地址", "攀岩类型", "日票", "含租鞋", "学生价", "月会员", "入会费", "月会员回本次数"] if zh else
                ["Gym", "Area", "Address", "Climbing", "Day pass", "With rental shoes", "Student", "Monthly", "Initiation fee", "Pays off after"])
        rows = []
        order = sorted(self.gyms, key=lambda g: (g[2] != "NY", g[4] if g[4] is not None else 999, g[0]))
        for g in order:
            name, ar, _, first, day, stu, mon = g[:7]
            cond = self.cond.get(name) if stu is not None else None
            stu_cell = money(stu) + ("<small>%s</small>" % H.escape(t(cond)) if cond else "")
            be = ((("%s 次" if zh else "%s visits") % round(mon / day, 1)) if mon and day else "—")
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
                     "价格以各岩馆标价为准，可能另加销售税；“月会员回本次数”= 月会员价 ÷ 日票价。") % (
                n_ny, n_nj, yr, MON[mo], day, nyc[0], nyc[1], nj[0], nj[1])
        else:
            title = "All %d gyms at a glance" % len(self.gyms)
            intro = ("Day pass, student and membership prices for %d climbing gyms in NYC and %d in North Jersey, updated %s %d, %d. "
                     "The cheapest day pass in NYC is at %s ($%s); in New Jersey it is at %s ($%s). "
                     "Prices are as listed by each gym and sales tax may apply. “Pays off after” is the monthly price divided by the day pass price.") % (
                n_ny, n_nj, mo, day, yr, nyc[0], nyc[1], nj[0], nj[1])
        return "\n".join([
            '<section id="all-gyms" class="gymtab%s" aria-labelledby="all-gyms-h">' % ("" if SHOW_PRICE_TABLE else " gymtab-hidden"),
            '<h2 id="all-gyms-h">%s</h2>' % H.escape(title),
            "<p>%s</p>" % H.escape(intro),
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
        out = ["# NYNJ Climbing Gym Guide", "",
               "> Independent, ad-free comparison of %d indoor climbing gyms in New York City and North New Jersey: "
               "day pass, rental shoes, student prices, monthly memberships, initiation fees, how many visits a membership "
               "pays off after, and a weekly calendar of climbing deals and community nights. Prices are as listed by each gym "
               "(sales tax may apply), last updated %s %d, %d. Available in English and Chinese (纽约新泽西岩馆指南)." % (len(self.gyms), mo, day, yr), "",
               "No ads, no affiliate links, and gyms cannot pay to be listed. Corrections come from climbers and are checked "
               "against each gym's own website.", "",
               "## Pages", "",
               "- [Gym map and price table](%s): all gyms with day pass, student and membership prices" % BASE,
               "- [Calendar](%scalendar.html): weekly deals (student days, BOGO passes) and community nights (women, LGBTQ+, BIPOC, beginners)" % BASE,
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
EV_AUD = {"student": "Students", "women": "Women", "lgbtq": "LGBTQ+", "bipoc": "BIPOC", "everyone": "Open to all", "other": "Community"}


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
    out = ["# NYNJ Climbing Gym Guide: full data", "",
           "> Every price and recurring event on the NYNJ Climbing Gym Guide (%s), as plain text. Prices are as listed by each gym "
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
                "- Membership pays off after: %s" % ("%s visits a month" % round(g[6] / g[4], 1) if g[6] and g[4] else "n/a"),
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
