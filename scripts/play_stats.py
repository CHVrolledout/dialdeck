"""Dial Deck's numbers from its public Google Play page, for the website (run daily by .github/workflows/play-stats.yml).

Writes play.json ({"downloads": "100+", "released": "Nov 6, 2026", "updated": "Nov 24, 2026"}, keys never change;
the onesectolive.com homepage reads it) and puts the same values into index.html (the <b data-play="..."> tags).
Changes files only when a value changed. If Play can't be read, nothing is written and the run fails, so the last
good numbers stay on the site.

    python3 scripts/play_stats.py
"""
import json
import os
import re
import sys
import urllib.request

APP = "com.himavarshan.dialdeck"
URL = f"https://play.google.com/store/apps/details?id={APP}&hl=en&gl=US"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(HERE, "play.json")
PAGE_PATH = os.path.join(HERE, "index.html")
DATE = re.compile(r"^[A-Z][a-z]{2} \d{1,2}, \d{4}$")       # Nov 6, 2026
DOWNLOADS = re.compile(r"^\d[\d,.]*[KMB]?\+$")              # 100+, 1,000+, 10K+


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (play-stats for onesectolive.com)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def dig(x, *path):
    try:
        for p in path:
            x = x[p]
        return x
    except (IndexError, KeyError, TypeError):
        return None


def read(html):
    """The three values from Play's page data (ds:5), with the visible text as a fallback."""
    found = {}
    m = re.search(r"AF_initDataCallback\(\{key: 'ds:5', hash: '[^']*', data:(.*?), sideChannel: \{\}\}\);</script>", html, re.S)
    if m:
        try:
            app = json.loads(m.group(1))[1][2]
            found["downloads"] = dig(app, 13, 0)
            found["released"] = dig(app, 10, 0)
            found["updated"] = dig(app, 112, "146", 0, 0)
        except (ValueError, IndexError, TypeError):
            pass
    text = re.sub(r"<[^>]+>", " ", html)
    if not found.get("downloads"):
        m = re.search(r"(\d[\d,.]*[KMB]?\+)\s+Downloads", text)
        found["downloads"] = m and m.group(1)
    if not found.get("updated"):
        m = re.search(r"Updated on\s+([A-Z][a-z]{2} \d{1,2}, \d{4})", text)
        found["updated"] = m and m.group(1)
    ok = {
        "downloads": found.get("downloads") if isinstance(found.get("downloads"), str) and DOWNLOADS.match(found["downloads"]) else None,
        "released": found.get("released") if isinstance(found.get("released"), str) and DATE.match(found["released"]) else None,
        "updated": found.get("updated") if isinstance(found.get("updated"), str) and DATE.match(found["updated"]) else None,
    }
    return ok


def main():
    try:
        old = json.load(open(JSON_PATH, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    try:
        new = read(fetch())
    except Exception as e:  # network, Play down: keep what's there
        print(f"Couldn't read Google Play ({e}); the site keeps {old or 'its current numbers'}")
        return 1
    # Downloads and the release date must come through (else Play's page changed: fail, so someone looks);
    # only the last-update date may keep its last good value
    if not new["downloads"] or not new["released"]:
        print(f"Couldn't find the numbers on the Play page (got {new}); nothing changed")
        return 1
    if not new["updated"] and old.get("updated"):
        print(f"Play gave no last-update date this time; keeping {old['updated']}")
        new["updated"] = old["updated"]
    stats = {"downloads": new["downloads"], "released": new["released"], "updated": new["updated"] or ""}
    print("Google Play:", stats)
    if stats != old:
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(stats, f, ensure_ascii=False)
            f.write("\n")
        print("play.json updated")
    page = open(PAGE_PATH, encoding="utf-8").read()
    updated = page
    for k, v in stats.items():
        updated = re.sub(rf'(<b data-play="{k}">)[^<]*(</b>)', lambda m: m.group(1) + v + m.group(2), updated)
    if updated != page:
        with open(PAGE_PATH, "w", encoding="utf-8") as f:
            f.write(updated)
        print("index.html updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
