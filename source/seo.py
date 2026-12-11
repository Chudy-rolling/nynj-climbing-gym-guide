"""Crawler-friendly extras for the build: a static gym table, meta tags, structured data, sitemap and robots.txt.

AI crawlers and many search bots do not run JavaScript, so everything they should be able to quote
(the gym prices) is also written into the HTML here, in English and in Chinese.
"""
import re, os, json, html as H

BASE = "https://chudy-rolling.github.io/nynj-climbing-gym-guide/"
# The price table under the map stays in the HTML for search engines and AI assistants either way.
# False hides it from visitors (owner hasn't approved showing it yet); set True once it's confirmed in the design canvas.
SHOW_PRICE_TABLE = False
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
                    "address": {"@type": "PostalAddress", "addressLocality": city, "addressRegion": state, "addressCountry": "US"},
                    "makesOffer": offers}})
            graph.append({"@type": "ItemList", "name": "Climbing gyms in NYC and North Jersey", "numberOfItems": len(items), "itemListElement": items})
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

        cols = (["岩馆", "地区", "攀岩类型", "日票", "含租鞋", "学生价", "月会员", "入会费", "月会员回本次数"] if zh else
                ["Gym", "Area", "Climbing", "Day pass", "With rental shoes", "Student", "Monthly", "Initiation fee", "Pays off after"])
        rows = []
        order = sorted(self.gyms, key=lambda g: (g[2] != "NY", g[4] if g[4] is not None else 999, g[0]))
        for g in order:
            name, ar, _, first, day, stu, mon = g[:7]
            cond = self.cond.get(name) if stu is not None else None
            stu_cell = money(stu) + ("<small>%s</small>" % H.escape(t(cond)) if cond else "")
            be = ((("%s 次" if zh else "%s visits") % round(mon / day, 1)) if mon and day else "—")
            rows.append('<tr><th scope="row"><a href="%s" rel="noopener">%s</a></th><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                H.escape(self.url.get(name, "#")), H.escape(name), H.escape(area(ar)), H.escape(climb(g[12])),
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
            out.append("- %s, %s: day pass %s, student %s, monthly %s; %s" % (g[0], g[1], money(g[4]), stu if g[5] is not None else "n/a", money(g[6]), g[12].lower()))
        out += ["", "## Optional", "", "- [Sitemap](%ssitemap.xml)" % BASE, ""]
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
