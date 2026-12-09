#!/usr/bin/env python3
"""Free naturalness aid: runs Italian unit text through the public LanguageTool API (open source, free tier,
rate limited). Flags spelling, grammar and style hits. It cannot judge idiom; see docs/research/NATURALNESS.md.
Usage: tools/lt_check.py [files...]   (default: all languages/it/content/*/*.json)"""
import glob, json, sys, time, urllib.parse, urllib.request

API = "https://api.languagetool.org/v2/check"

def strings(u):
    out = [u["reading"]["text"]] if u.get("reading") else []
    for e in u.get("exercises", []):
        p = e["prompt"]
        if "____" in p:
            out.append(p.replace("____", e["answer"]))
        elif e["type"] == "order":
            out.append(e["answer"])
        elif e["answer"] and e["answer"][0].isupper():
            out.append(e["answer"])
    for v in u.get("vocab", []):
        out.append(v["it"])
    return out

def check(text):
    data = urllib.parse.urlencode({"language": "it", "text": text}).encode()
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(API, data=data), timeout=30) as r:
                return json.load(r)["matches"]
        except Exception as ex:
            time.sleep(10 * (attempt + 1))
    return None

def main():
    files = sys.argv[1:] or sorted(glob.glob("languages/it/content/*/*.json"))
    total = 0
    for f in files:
        u = json.load(open(f))
        text = "\n".join(strings(u))
        m = check(text)
        if m is None:
            print(f"{f}: API unavailable"); continue
        for x in m:
            ctx = x["context"]["text"][max(0, x["context"]["offset"] - 25): x["context"]["offset"] + x["context"]["length"] + 25]
            rid = x["rule"]["id"]
            if rid in ("UPPERCASE_SENTENCE_START",): continue
            total += 1
            print(f"{f}: [{rid}] {x['message'][:90]} | ...{ctx.strip()}... -> {[r['value'] for r in x['replacements'][:3]]}")
        time.sleep(4)
    print(f"{total} hit(s)")

main()
