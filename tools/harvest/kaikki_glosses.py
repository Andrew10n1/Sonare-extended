#!/usr/bin/env python3
"""Extracts short English glosses for Italian words from the Wiktionary dump processed by Wiktextract
(kaikki.org, data CC BY-SA 4.0, human-written). Writes a compact word -> gloss map to the cache dir."""
import json, os, re, sys
CACHE = os.environ.get("HARVEST_CACHE", os.path.expanduser("~/work/data"))
SRC = os.path.join(CACHE, "kaikki.org-dictionary-Italian.jsonl")
OUT = os.path.join(CACHE, "glosses.json")
FORM = re.compile(r"^(inflection of|plural of|feminine|masculine|first|second|third|past participle|gerund|alternative|obsolete|dated|misspelling|apocopic|elision|clipping|superlative|diminutive|augmentative|form of)", re.I)
out = {}
for line in open(SRC, encoding="utf-8"):
    if '"lang_code": "it"' not in line: continue
    d = json.loads(line)
    w = d.get("word", "").lower()
    if not w or " " in w: continue
    gl = []
    for s in d.get("senses", []):
        if {"form-of", "alt-of", "obsolete", "archaic", "dated", "rare"} & set(s.get("tags", [])): continue
        g = (s.get("glosses") or [""])[0].strip()
        g = re.sub(r"\s*\([^)]*\)", "", g).strip()
        if not g or len(g) > 60 or FORM.match(g): continue
        gl.append(g)
    if gl:
        cur = out.setdefault(w, [])
        for g in gl[:2]:
            if g not in cur and len(cur) < 2: cur.append(g)
json.dump({k: "; ".join(v) for k, v in out.items()}, open(OUT, "w"), ensure_ascii=False)
print(len(out), "words with glosses")
