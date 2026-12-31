/* Language switch (English / 中文) and small layout helpers for Gym Topo. */
(function () {
  // English pages live at the site root, Chinese pages under /zh/ (separate addresses, so search engines and AI see both).
  var isZh = /\/zh\/(gyms\/)?[^\/]*$/.test(location.pathname), inGyms = /\/gyms\/[^\/]*$/.test(location.pathname);
  var file = location.pathname.split("/").pop() || "index.html";
  var params = new URLSearchParams(location.search);
  var q = params.get("lang"), saved = null;
  try { saved = localStorage.getItem("lang"); } catch (e) {}
  var want = q === "zh" || q === "en" ? q : saved;
  if (want === "zh" && !isZh || want === "en" && isZh && q) {
    // Old ?lang=zh links, or a reader who chose Chinese before: open the matching page in the other language.
    params.delete("lang");
    var rest = params.toString();
    try { localStorage.setItem("lang", want); } catch (e) {}
    location.replace((inGyms ? (isZh ? "../../gyms/" : "../zh/gyms/") : isZh ? "../" : "zh/") + file + (rest ? "?" + rest : "") + location.hash);
    return;
  }
  var lang = isZh ? "zh" : "en";
  try { localStorage.setItem("lang", lang); } catch (e) {}
  window.siteLang = lang;
  document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";

  var T = {
    // header and shared
    "中文": "EN",
    "Map": "地图", "Calendar": "日历", "Student discounts": "学生优惠", "Contact": "联系我们",
    "Gym Topo": "Gym Topo 岩馆指南",
    "NYC & North Jersey": "纽约 · 北新泽西",
    // map page
    "Find your climbing gym in NYC & New Jersey": "找到适合你的纽约和新泽西岩馆",
    "Where": "地区", "Anywhere": "全部", "NYC": "纽约市", "New Jersey": "新泽西",
    "Cheapest day pass in": "最便宜的日票：", "North Jersey": "北新泽西", "Regular day pass, lowest first, as each gym lists it before tax.": "普通日票，从低到高，价格以各岩馆标价为准（未含税）。", "See all gyms →": "在地图上查看全部岩馆 →",
    "Filters": "筛选", "Day pass": "日票", "Gyms with": "筛选", "Ropes": "有绳索攀岩", "Student discount*": "有学生优惠*", "No initiation fee": "无入会费",
    "* Some student discounts only apply on certain days or to certain ages. Tap a gym to see the terms.": "* 部分学生优惠只限特定日期或年龄，点开岩馆可看具体条件。",
    "Showing": "显示", "of 22 gyms": "/ 22 家岩馆",
    "Reset map": "重置地图", "N": "北",
    "Tap a hold to see more information.": "点地图上的岩点查看详情。",
    "day pass": "日票", "With rental shoes": "含租鞋", "Student": "学生价", "Monthly": "月会员",
    "Initiation fee": "入会费", "Pays off after": "回本次数", "Pays off, 1st mo": "首月回本", "Pays off, after": "之后每月回本", "See full details": "查看完整详情",
    "Under $25": "$25 以下",
    "Prices as listed by each gym; sales tax may apply.": "价格以各岩馆标价为准，可能另加销售税。",
    "Outlines: NYC City Planning, US Census Bureau.": "轮廓：纽约市规划局、美国人口普查局",
    "None": "无", "None listed": "未列出", "Yes, varies": "有，金额不一",
    "Hudson River": "哈德逊河", "East River": "东河", "Long Island Sound": "长岛海峡",
    "Manhattan": "曼哈顿", "Brooklyn": "布鲁克林", "Queens": "皇后区", "Bronx": "布朗克斯",
    "Jersey City": "泽西市", "Newark": "纽瓦克", "Paterson": "帕特森", "Morristown": "莫里斯敦",
    "Staten Island": "史泰登岛", "Harlem": "哈莱姆", "Upper East Side": "上东区", "Midtown": "中城", "Chelsea": "切尔西", "Lower East Side": "下东区",
    "Financial District": "金融区", "Williamsburg": "威廉斯堡", "Greenpoint": "格林波因特", "Bushwick": "布什维克", "Downtown Brooklyn": "布鲁克林市中心",
    "Park Slope": "公园坡", "Long Island City": "长岛市", "Astoria": "阿斯托里亚", "Hoboken": "霍博肯", "Central Park": "中央公园", "Prospect Park": "展望公园",
    "Upper Bay": "上湾", "Harlem River": "哈莱姆河", "Newark Bay": "纽瓦克湾", "Atlantic Ocean": "大西洋", "Westchester": "韦斯特切斯特", "Connecticut": "康涅狄格",
    "Long Island": "长岛", "Yonkers": "扬克斯", "White Plains": "白原市", "Paramus": "帕拉默斯", "Elizabeth": "伊丽莎白", "Summit": "萨米特", "Bayonne": "贝永", "Wayne": "韦恩",
    "Bouldering only": "仅抱石", "Top rope, lead": "顶绳、先锋",
    "Weekdays before 5pm, with student ID": "工作日 5pm 前，需学生证",
    "Ages 14–20, or students verified at the desk": "14–20 岁，或在前台验证的学生",
    "Ages 22 & under — age-based, not a student discount": "22 岁及以下（按年龄，非学生优惠）",
    "College or grad students, with a .edu email or student ID": "大学生或研究生，用 .edu 邮箱或学生证验证",
    "Wednesdays only (student day)": "仅周三（学生日）",
    "Ages 20 and under": "20 岁及以下",
    "College students, Tuesdays and Thursdays": "大学生，周二和周四",
    "Full-time students only": "仅限全日制学生",
    "Students, with a valid student ID": "学生，需有效学生证",
    "Mondays only (student day)": "仅周一（学生日）",
    "College night, Thursdays from 4pm": "大学生夜，周四 4pm 起",
    // calendar
    "Plan your climbing week": "安排你这一周的攀岩",
    "Who": "人群", "All": "全部", "Students": "学生", "Women": "女性", "LGBTQ+": "LGBTQ+", "BIPOC": "BIPOC",
    "Open to all": "所有人", "Community": "社群",
    "Today": "今天", "All day": "全天", "Time not listed": "时间未列出",
    "Mon": "周一", "Tue": "周二", "Wed": "周三", "Thu": "周四", "Fri": "周五", "Sat": "周六", "Sun": "周日",
    "Click an event to see the gym, price and where the info comes from.": "点一个活动，查看岩馆、价格和信息来源。",
    "Non-members": "非会员", "Members": "会员", "See more details": "查看更多详情",
    "Weekly deals repeat every week. Monthly nights only appear in the weeks they happen, like the 3rd Thursday. Most community nights are free for that gym's members.": "每周优惠每周都有；每月一次的活动只出现在举办的那一周，比如每月第 3 个周四。大多数社群活动对该馆会员免费。",
    "Student special": "学生特价日", "Ladies special": "女士特价日",
    "BOGO adult day pass": "成人日票买一送一", "BOGO day pass": "日票买一送一",
    "Student day pass": "学生日票", "Happy hour day pass": "欢乐时段日票",
    "Ladies night": "女士夜", "Ladies Night": "女士夜",
    "College student night": "大学生夜", "Beginner night: free rentals": "新手夜：免费租装备",
    "Community Night": "社区夜", "50+ Climb Night": "50+ 攀岩夜",
    "Queer Climb Night": "Queer 攀岩夜", "BIPOC Climb Night": "BIPOC 攀岩夜", "BIPOC Meetup": "BIPOC 聚会",
    "CLIMB/R social night": "CLIMB/R 交友夜", "Member Night Meetup": "会员之夜", "New Member Meetup": "新会员见面会", "Student Night": "学生夜", "Trivia Community Night": "问答社区夜", "QTPOC on the Rocks": "QTPOC on the Rocks 聚会", "Boulder & Wiser (40+)": "Boulder & Wiser（40 岁以上）", "Sober Social Sesh": "无酒精社交攀岩夜", "Babes on Boulders": "Babes on Boulders 女性攀岩", "Climb & Connect": "Climb & Connect 攀岩聚会", "Board Night": "训练板之夜", "Short & Sweet": "Short & Sweet 小个子攀岩", "Discounted day pass": "日票有折扣", "Discounted day pass, free gear": "日票有折扣，装备免费", "Day pass required": "需买日票", "Asian Ascenders": "Asian Ascenders 亚裔攀岩", "Ladies Crew Meetup": "女士攀岩聚会", "Spectrum LGBTQ+ Meetup": "Spectrum LGBTQ+ 聚会", "Members can bring a friend": "会员可带一位朋友", "Members only": "仅限会员", "Free, plus a guest pass": "免费，另送一张 guest pass", "Adaptive Climb Night": "适应性攀岩夜", "Women Crush Wednesdays": "女性攀岩周三", "Queers4Climbing": "Queers4Climbing 酷儿攀岩夜", "Education Night (students + teachers)": "教育之夜（学生 + 老师）", "Adaptive Climbing Group": "适应性攀岩小组",
    "ParaCliffHangers adaptive": "ParaCliffHangers 适应性攀岩", "The Phoenix (sober climbing)": "The Phoenix（戒酒者攀岩）",
    "Trans, Non-binary, Intersex Climbing": "跨性别、非二元和间性人攀岩", "CRUX Newbie Night": "CRUX 新人夜",
    "CRUX LGBTQIA+ Meetup": "CRUX LGBTQIA+ 聚会", "Transcend Meetup": "Transcend 聚会",
    "$12 ($17 with rental)": "$12（含租赁 $17）", "$14 (18 and under or student ID)": "$14（18 岁及以下或持学生证）",
    "$14 + $6 rental": "$14 + 租装备 $6", "$15 (women and nonbinary, up to V2)": "$15（女性和非二元，限 V2 及以下）",
    "$15 with gear": "$15 含装备", "$18 with gear": "$18 含装备", "$20 with gear": "$20 含装备", "$23, free gear": "$23，装备免费", "$17 with gear": "$17 含装备", "$15, rentals included": "$15，含租赁",
    "$18 ($21 with gear)": "$18（含装备 $21）", "Buy one, get one": "买一送一", "Free": "免费",
    "Free rentals with a day pass": "买日票免费租装备", "Price not listed": "价格未列出", "Not listed": "未列出",
    "Included with membership": "会员已包含",
    "Holiday day pass": "假日特价日票", "Bring a Friend": "带朋友来", "50% off for both of you": "两人都打五折", "Bring a guest": "可带一位朋友",
    "$10, sign up ahead": "$10，需提前报名", "Before 12pm": "中午 12 点前", "This day only": "仅此一天", "· This day only": "· 仅此一天",
    // contact
    "Help keep this guide right": "帮这份指南保持准确",
    "Prices and community nights change all the time. This guide stays accurate because climbers tell us when something's off.": "价格和社群活动经常变化。这份指南能保持准确，靠的是岩友们发现问题时告诉我们。",
    "What happens after you send it": "提交之后",
    "Tell us what changed and, if you can, where you saw it.": "告诉我们哪里变了，最好附上在哪里看到的。",
    "We check it against the gym's own website or posts.": "我们对照岩馆官网或官方帖子核实。",
    "We update the guide and the \"Data updated\" date at the top.": "我们更新指南，并更新页面顶部的数据更新日期。",
    "Independent, no ads.": "独立运营，没有广告。",
    "Gyms can't pay to be listed or to change what's here. If you work at a gym, you're welcome to send updates too, with a link to your official page.": "岩馆不能付费上榜或修改这里的内容。如果你在岩馆工作，也欢迎附上官方页面链接来提交更新。",
    // share
    "Share": "分享", "Share this guide": "分享这份指南", "Copy link": "复制链接", "Copied!": "已复制！", "Close": "关闭",
    // likes
    "Found this guide useful?": "觉得这份指南有用？",
    "Found this guide useful? A like tells me it's worth keeping up.": "觉得这份指南有用？点个赞，鼓励我继续更新。",
    "A like tells me it's worth keeping up.": "点个赞，鼓励我继续更新。",
    "Like": "点赞", "Thanks!": "谢谢！", "Liked. Thank you!": "已点赞，谢谢你！",
    "Thanks for the encouragement!": "谢谢你的鼓励！", "Like this guide": "给这份指南点赞",
    // aria labels
    "Previous week": "上一周", "Next week": "下一周"
  };
  var MONTHS = { Jan: 1, Feb: 2, Mar: 3, Apr: 4, May: 5, Jun: 6, Jul: 7, Aug: 8, Sep: 9, Oct: 10, Nov: 11, Dec: 12 };
  var DAYS = { Sunday: "周日", Monday: "周一", Tuesday: "周二", Wednesday: "周三", Thursday: "周四", Friday: "周五", Saturday: "周六" };
  var CLIMB = { "Bouldering": "抱石", "top rope": "顶绳", "lead": "先锋", "auto belay": "自动保护", "speed wall": "速度墙", "roped climbing": "绳索攀岩", "Top rope": "顶绳" };
  var ORD = { "1st": "第 1 个", "2nd": "第 2 个", "3rd": "第 3 个", "4th": "第 4 个", "Last": "最后一个", "2nd-to-last": "倒数第 2 个" };
  function ords(s) { return s.split(" & ").map(function (o) { return (ORD[o] || o).replace(/ 个$/, ""); }).join("、") + " 个"; }

  var R = [
    [/^Data updated (\w{3}) (\d+), (\d{4})( · Times and prices can change, so check the gym's page before you go)?$/, function (m) {
      return "数据更新于 " + m[3] + " 年 " + MONTHS[m[1]] + " 月 " + m[2] + " 日" + (m[4] ? " · 时间和价格可能变化，出发前请查看岩馆官网" : ""); }],
    [/^(\d+) events? this week$/, function (m) { return "本周 " + m[1] + " 个活动"; }],
    [/^(\w{3}) (\d+) – (?:(\w{3}) )?(\d+), (\d{4})$/, function (m) {
      var newYear = m[1] === "Dec" && m[3] === "Jan";
      return (newYear ? "" : m[5] + " 年 ") + MONTHS[m[1]] + " 月 " + m[2] + " 日 – " + (newYear ? m[5] + " 年 " : "") + (m[3] ? MONTHS[m[3]] + " 月 " : "") + m[4] + " 日"; }],
    [/^(Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday), (\w{3}) (\d+)$/, function (m) { return MONTHS[m[2]] + " 月 " + m[3] + " 日 " + DAYS[m[1]]; }],
    [/^(·\s*)?Every (\w+day)$/, function (m) { return (m[1] || "") + "每" + DAYS[m[2]]; }],
    [/^(·\s*)?(.+) (\w+day) of each month$/, function (m) { return (m[1] || "") + "每月" + ords(m[2]) + DAYS[m[3]]; }],
    [/^From (\d+(?::\d+)?[ap]m)$/, function (m) { return m[1] + " 起"; }],
    [/^Up to \$(\d+)$/, function (m) { return "最高 $" + m[1]; }],
    [/^([\d.]+) visits$/, function (m) { return m[1] + " 次"; }],
    [/^([\d.]+) visits\/mo$/, function (m) { return "每月 " + m[1] + " 次"; }],
    [/^(\d+) Gravity Vaults$/, function (m) { return m[1] + " 家 Gravity Vault"; }],
    [/^([A-Za-z .'-]+), (NY|NJ)$/, function (m) { var c = {"Hoboken": "霍博肯", "Montclair": "蒙特克莱尔", "Chatham": "查塔姆", "Upper Saddle River": "上萨德尔里弗", "Hackensack": "哈肯萨克", "Fairfield": "费尔菲尔德", "Randolph": "伦道夫"}; return (T[m[1]] || c[m[1]] || m[1]) + "，" + (m[2] === "NY" ? "纽约" : "新泽西"); }],
    [/^(\d+) gyms$/, function (m) { return m[1] + " 家岩馆"; }],
    [/^(\d+) gyms in NYC · Zoom in$/, function (m) { return "纽约市 " + m[1] + " 家岩馆 · 放大查看"; }],
    [/^A like tells me it's worth keeping up\. (\d+) climbers? liked it so far\.$/, function (m) { return "点个赞，鼓励我继续更新。已有 " + m[1] + " 位岩友点赞。"; }],
    [/^You and (\d+) other climbers? liked this\.$/, function (m) { return "你和另外 " + m[1] + " 位岩友点了赞。"; }],
    [/^(\d+) climbers? liked this$/, function (m) { return m[1] + " 位岩友点了赞"; }],
    [/^\* Student discount: (.+)$/, function (m) { return "* 学生优惠条件：" + (T[m[1]] || m[1]); }],
    [/^(Bouldering|Top rope)(, .+)$/, function (m) { return (m[1] + m[2]).split(", ").map(function (x) { return CLIMB[x] || x; }).join("、"); }]
  ];
  function tr(s) {
    var lead = s.match(/^\s*/)[0], tail = s.match(/\s*$/)[0], core = s.trim();
    if (!core) return s;
    if (T.hasOwnProperty(core)) return lead + T[core] + tail;
    for (var i = 0; i < R.length; i++) { var m = core.match(R[i][0]); if (m) return lead + R[i][1](m) + tail; }
    return s;
  }
  function trList(s) { // aria-labels like "Name, Gym, 7pm–9pm"
    if (T.hasOwnProperty(s)) return T[s];
    var full = tr(s); if (full !== s) return full;
    return s.replace(/day pass \$/, "日票 $").split(", ").map(function (p) { return tr(p); }).join("，");
  }
  var PAGE_TITLES = {
    "Cheapest Climbing Gyms in NYC & NJ: Day Pass Prices · Gym Topo": "Gym Topo 岩馆指南 · 纽约新泽西",
    "Calendar · Gym Topo NYC & North Jersey": "日历 · Gym Topo 岩馆指南",
    "Contact · Gym Topo NYC & North Jersey": "联系我们 · Gym Topo 岩馆指南"
  };
  var enTitle = null;

  window.dcTranslate = function (root) {
    if (lang !== "zh") return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, list = [];
    while ((n = w.nextNode())) list.push(n);
    list.forEach(function (t) { var v = tr(t.nodeValue); if (v !== t.nodeValue) t.nodeValue = v; });
    root.querySelectorAll("[aria-label],[placeholder],[title]").forEach(function (el) {
      ["aria-label", "placeholder", "title"].forEach(function (a) { var v = el.getAttribute(a); if (v) el.setAttribute(a, trList(v)); });
    });
  };

  window.dcAfterRender = function (root) {
    if (enTitle === null) enTitle = document.title;
    document.title = lang === "zh" ? (PAGE_TITLES[enTitle] || enTitle) : enTitle;
    // On phones the gym card sits under the map: reserve room for it.
    var card = root.querySelector(".card");
    if (card) document.documentElement.style.setProperty("--cardH", card.offsetHeight + "px");
  };
  window.addEventListener("resize", function () { if (window.dcAfterRender) window.dcAfterRender(document.getElementById("dc-root") || document.body); });

  // The language button is a plain link to the other language's page; remember the choice for next time.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-lang-toggle]");
    if (!a) return;
    try { localStorage.setItem("lang", lang === "zh" ? "en" : "zh"); } catch (err) {}
  });
})();

/* Phone header: one menu button holds the page links, Contact and Share (shown by site.css under 900px). */
(function () {
  var M = '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/></svg>';
  var X = '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12"/><path d="M18 6L6 18"/></svg>';
  function init() {
    if (!document.body || document.querySelector(".menubtn")) return;
    var zh = window.siteLang === "zh", root = document.documentElement;
    var b = document.createElement("button");
    b.type = "button"; b.className = "menubtn";
    function set(o) {
      root.classList.toggle("menu-open", o);
      b.setAttribute("aria-expanded", o ? "true" : "false");
      b.setAttribute("aria-label", o ? (zh ? "关闭菜单" : "Close menu") : (zh ? "菜单" : "Menu"));
      b.innerHTML = o ? X : M;
    }
    set(false);
    b.addEventListener("click", function (e) { e.stopPropagation(); set(!root.classList.contains("menu-open")); });
    document.addEventListener("click", function (e) {
      if (root.classList.contains("menu-open") && !(e.target.closest && e.target.closest("header, .sharebox"))) set(false);
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && root.classList.contains("menu-open")) { set(false); b.focus(); } });
    document.body.appendChild(b);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
