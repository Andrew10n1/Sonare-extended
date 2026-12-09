#!/usr/bin/env python3
"""Language-neutral concept map. Illustrations live once per concept id in art/concepts/<id>.* and every language
maps its words to concept ids in languages/<code>/concepts.json. A new language reuses all art.
Usage: concept_map.py build <lang>   (seed a map from unit glosses; edit by hand to fix senses)
       concept_map.py check          (list concepts without art; exit 1 with --strict)"""
import glob, json, os, re, sys
def slug(g): return re.sub(r"[^a-z]+", "-", g.split(";")[0].split(",")[0].strip().lower()).strip("-")
def build(lang):
    m = {}
    for f in sorted(glob.glob(f"languages/{lang}/content/*/unit-*.json")):
        for v in json.load(open(f)).get("vocab", []): m.setdefault(v["it"], slug(v["en"]))
    json.dump(dict(sorted(m.items())), open(f"languages/{lang}/concepts.json", "w"), ensure_ascii=False, indent=1)
    print(len(m), "words mapped")
def check(strict):
    have = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob("art/concepts/*")}
    need = {c for p in glob.glob("languages/*/concepts.json") for c in json.load(open(p)).values()}
    miss = sorted(need - have); print(f"{len(need)} concepts, {len(have & need)} with art, {len(miss)} without")
    if strict and miss: sys.exit(1)
if sys.argv[1] == "build": build(sys.argv[2])
else: check("--strict" in sys.argv)
