#!/usr/bin/env python3
"""Release gate: a public or sold build must contain only openly licensed items.
Usage: release_gate.py [--public]. Without --public it only prints the licence mix per level."""
import glob, json, sys, collections
mix = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob("languages/*/content/*/*.json")):
    u = json.load(open(f))
    for s in u.get("sources", []): mix[(u["language"], u["level"])][(s["type"], s["licenceStatus"])] += 1
bad = 0
for k, c in sorted(mix.items()):
    print(k, dict(c)); bad += sum(n for (t, st), n in c.items() if st != "open")
if "--public" in sys.argv and bad:
    print(f"RELEASE GATE: {bad} unlicensed item(s) block a public build"); sys.exit(1)
