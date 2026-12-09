#!/usr/bin/env python3
"""Fetch short human-written excerpts from Italian Wikimedia projects (CC BY-SA 4.0) and rate their level
by word-frequency coverage. Usage: wiki_excerpts.py <project> <title>...   e.g. it.wikivoyage.org Roma Firenze
Output: JSON candidates to stdout. Polite: descriptive UA, 1 request per second, API only."""
import json, os, re, sys, time, urllib.parse, urllib.request
UA = "Sonare-extended-research/0.1 (private learning app; contact via GitHub Andrew10n1)"
FREQ = os.path.expanduser("~/work/data/it_50k.txt")
rank = {}
for i, l in enumerate(open(FREQ, encoding="utf-8")): rank.setdefault(l.split()[0], i + 1)
def api(host, title):
    q = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "exsectionformat": "plain",
        "titles": title, "format": "json", "redirects": 1})
    r = urllib.request.Request(f"https://{host}/w/api.php?{q}", headers={"User-Agent": UA})
    return json.load(urllib.request.urlopen(r, timeout=30))
def level(words):
    ws = [w for w in words if w.isalpha()]
    cov = lambda n: sum(1 for w in ws if rank.get(w.lower(), 10**9) <= n) / max(1, len(ws))
    return {"top1200": round(cov(1200), 2), "top2500": round(cov(2500), 2), "top5000": round(cov(5000), 2)}
host, titles = sys.argv[1], sys.argv[2:]
out = []
for t in titles:
    page = next(iter(api(host, t)["query"]["pages"].values())); time.sleep(1)
    for p in (page.get("extract") or "").split("\n"):
        w = p.split()
        if 35 <= len(w) <= 110 and p.rstrip().endswith("."):
            out.append({"text": p.strip(), "words": len(w), **level(w), "url": f"https://{host}/wiki/{urllib.parse.quote(page['title'].replace(' ', '_'))}",
                "type": host.split(".")[1], "licence": "CC BY-SA 4.0", "licenceStatus": "open", "retrieved": time.strftime("%Y-%m-%d")})
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
