"""City data: source/cities/<city>/*.json is the one place to edit; the designs carry a copy so they work on the canvas.

  python3 source/citydata.py push          write the JSON into source/design (after editing the JSON)
  python3 source/citydata.py pull          read it back from source/design (after a design came from the canvas with new data)
  python3 source/citydata.py check         say whether the two agree; prepare.py runs this and stops the build if they don't

gyms.json        prices, address, coordinates, student terms, website, dates of the last check
events.json      weekly events, dates they are skipped (off), one-time events (once)
facilities.json  what the gym pages show beyond prices (read by gymdata.py)
map.json         outlines, marker and label positions; written by tools/mapgen, never by hand
city.json        the city's names in both languages
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = "nynj"
# The order of a row in the page's G array. map_x and map_y are the old hand-drawn positions; nothing reads them now.
GYM = ["name", "area", "region", "day_pass_with_shoes", "day_pass", "student_day_pass", "monthly", "network", "network_note",
       "map_x", "map_y", "initiation_fee", "climbing", "address", "lat", "lng"]
EVENT = ["gym", "region", "name", "weekday", "weeks", "start", "end", "price", "audience", "source", "time_note"]
ONCE = ["date", "gym", "region", "name", "start", "end", "price", "audience", "source", "time_note", "member_price"]
OFF = ["date", "gym", "name"]
MAPS = ["POS", "VB", "PLACES", "TAGS", "CLUS"]
SHAPES = ["land", "parks", "borders"]
J = lambda v: json.dumps(v, ensure_ascii=False)
C = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))

def path(city, name):
    return os.path.join(HERE, "cities", city, name)

def load(name, city=CITY):
    return json.load(open(path(city, name), encoding="utf-8"))

def site(city=CITY):
    """site.json (the brand) with the city's names added."""
    return {**json.load(open(os.path.join(HERE, "site.json"), encoding="utf-8")), **load("city.json", city)}

def save(name, data, city=CITY):
    """One gym or event per block, one position list per line, so a change shows up as a small diff."""
    os.makedirs(path(city, ""), exist_ok=True)
    if name == "map.json":
        out = "{\n" + ",\n".join("%s: %s" % (J(k), C(v)) for k, v in data.items()) + "\n}\n"
    elif name == "events.json":
        out = "{\n" + ",\n".join("%s: [\n%s\n]" % (J(k), ",\n".join("  " + J(r) for r in v)) if isinstance(v, list) else "%s: %s" % (J(k), J(v)) for k, v in data.items()) + "\n}\n"
    else:
        out = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    open(path(city, name), "w", encoding="utf-8").write(out)

# ---- one block of the design at a time -------------------------------------------------------------------------------
def _put(s, rx, new, what):
    s, n = re.subn(rx, lambda m: m.group(1) + new + m.group(2), s, count=1, flags=re.S)
    assert n == 1, "not found in the design: " + what
    return s

def _svg(s):
    """The three outline paths of the map, as (start, end) of each d attribute."""
    a = s.index('<svg aria-hidden="true" viewBox="{{ vb }}"'); b = s.index("</svg>", a)
    spans = [(a + m.start(1), a + m.end(1)) for m in re.finditer(r'<path d="([^"]*)"', s[a:b])]
    assert len(spans) == 3, "map outlines"
    return spans

def _prefixes(s):
    return dict(re.findall(r'(\w+) = "([^"]*)"', re.search(r"const MV = .*?;\n", s).group(0)))

def _rows(rows, keys, pre, trim):
    def src(u):
        for k, p in pre.items():
            if u == p: return k
            if u.startswith(p) and k in ("MV", "GV"): return "%s + %s" % (k, J(u[len(p):]))
        return J(u)
    out = []
    for r in rows:
        v = [r.get(k) for k in keys]
        while trim and v[-1] is None: v.pop()
        out.append("      [" + ", ".join(src(x) if k == "source" else J(x) for k, x in zip(keys, v)) + "]")
    return "[\n" + ",\n".join(out) + "\n    ]"

def _eval(body, pre):
    names = "|".join(pre)
    body = re.sub(r'\b(%s) \+ "([^"]*)"' % names, lambda m: J(pre[m.group(1)] + m.group(2)), body)
    return json.loads(re.sub(r'(?<=, )(%s)(?=[,\]])' % names, lambda m: J(pre[m.group(1)]), body))

DATE = r"(Data updated )\w{3} \d+, \d{4}()"

def fill_home(s, city=CITY):
    """The home page design with this city's gyms and map."""
    g, m = load("gyms.json", city), load("map.json", city)
    gy = g["gyms"]
    s = _put(s, r"(const G = )\[\[.*?\]\](;\n)", C([[x[k] for k in GYM] for x in gy]), "G")
    s = _put(s, r"(const COND = )\{.*?\}(;\n)", "{ " + J({x["name"]: x["student_terms"] for x in gy if x.get("student_terms")})[1:-1] + " }", "COND")
    s = _put(s, r"(const URL = )\{.*?\}(;\n)", J({x["name"]: x["website"] for x in gy}), "URL")
    s = _put(s, r"(const SHORT = )\{.*?\}(;\n)", "{ " + J({x["name"]: x["map_label"] for x in gy if x.get("map_label")})[1:-1] + " }", "SHORT")
    for k in MAPS:
        s = _put(s, r"(const %s = )\{.*?\}(;\n)" % k, C(m[k]), k)
    for (a, b), k in reversed(list(zip(_svg(s), SHAPES))):
        s = s[:a] + m[k] + s[b:]
    return _put(s, DATE, g["updated"], "date")

def fill_calendar(s, city=CITY):
    e = load("events.json", city); pre = _prefixes(s)
    s = _put(s, r"(const E = )\[.*?\n\s*\](;)", _rows(e["weekly"], EVENT, pre, True), "E")
    s = _put(s, r"(const OFF = )\[.*?\n\s*\](;)", _rows(e["off"], OFF, pre, False), "OFF")
    s = _put(s, r"(const ONCE = )\[.*?\n\s*\](;)", _rows(e["once"], ONCE, pre, False), "ONCE")
    return _put(s, DATE, e["updated"], "date")

def read_home(s):
    grab = lambda k: json.loads(re.search(r"const %s = (.*?);\n" % k, s).group(1))
    G, cond, url, short = grab("G"), grab("COND"), grab("URL"), grab("SHORT")
    gyms = []
    for r in G:
        assert len(r) == len(GYM), ("G row", r[0])
        x = dict(zip(GYM, r)); x["website"] = url[r[0]]
        if r[0] in cond: x["student_terms"] = cond[r[0]]
        if r[0] in short: x["map_label"] = short[r[0]]
        gyms.append(x)
    m = {k: grab(k) for k in MAPS}
    m.update({k: s[a:b] for (a, b), k in zip(_svg(s), SHAPES)})
    return {"updated": re.search(DATE, s).group(0)[len("Data updated "):], "gyms": gyms}, m

def read_calendar(s):
    pre = _prefixes(s)
    get = lambda n, keys: [dict((k, v) for k, v in zip(keys, r)) for r in _eval(re.search(r"const %s = (\[.*?\n\s*\]);" % n, s, re.S).group(1), pre)]
    return {"updated": re.search(DATE, s).group(0)[len("Data updated "):], "weekly": get("E", EVENT), "off": get("OFF", OFF), "once": get("ONCE", ONCE)}

FILES = [("WallColor.dc.html", fill_home), ("Calendar.dc.html", fill_calendar)]

def _read(design):
    r = lambda f: open(os.path.join(design, f), encoding="utf-8").read()
    g, m = read_home(r("WallColor.dc.html"))
    return {"gyms.json": g, "map.json": m, "events.json": read_calendar(r("Calendar.dc.html"))}

def differences(design, city=CITY):
    return [n for n, d in _read(design).items() if d != load(n, city)]

def require_match(design, city=CITY):
    bad = differences(design, city)
    if bad:
        raise SystemExit("source/design and source/cities/%s disagree on %s.\nEdited the JSON? run: python3 source/citydata.py push\nTook new data from the canvas? run: python3 source/citydata.py pull" % (city, ", ".join(bad)))

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    design = os.path.join(HERE, "design")
    if cmd == "push":
        for f, fill in FILES:
            p = os.path.join(design, f); s = open(p, encoding="utf-8").read()
            open(p, "w", encoding="utf-8").write(fill(s))
    elif cmd == "pull":
        for n, d in _read(design).items(): save(n, d)
    bad = differences(design)
    print("differs: " + ", ".join(bad) if bad else "source/design and source/cities/%s agree" % CITY)
    sys.exit(1 if bad else 0)
