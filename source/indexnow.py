"""Tell Bing (and the other IndexNow engines) which pages changed. Run after a push has deployed:

    python3 source/indexnow.py            # every page in sitemap.xml
    python3 source/indexnow.py URL ...    # only these pages
"""
import os, re, sys, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo import BASE, INDEXNOW_KEY

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
urls = sys.argv[1:] or re.findall(r"<loc>(.*?)</loc>", open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read())
urls += [BASE + "llms.txt", BASE + "llms-full.txt"] if not sys.argv[1:] else []
body = json.dumps({"host": "chudy-rolling.github.io", "key": INDEXNOW_KEY,
                   "keyLocation": BASE + INDEXNOW_KEY + ".txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow:", r.status, "for", len(urls), "URLs")  # 200 or 202 = accepted
except urllib.error.HTTPError as e:
    print("IndexNow refused:", e.code, e.read()[:300].decode("utf-8", "replace"))
    sys.exit(1)
