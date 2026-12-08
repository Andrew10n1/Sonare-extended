#!/usr/bin/env python3
"""Scaffold a new language: languages/<code>/ plus a stub LanguagePack class.
Usage: tools/new_language.py <code> "<English name>" "<Native name>" <ttsLocale> [--root DIR] [--no-kotlin]
Then fill pack.json, taxonomy, content. Checklist: docs/ADD-A-LANGUAGE.md."""
import json, os, re, sys

def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    root = "."
    if "--root" in argv:
        root = argv[argv.index("--root") + 1]
        args = [a for a in args if a != root]
    if len(args) < 4:
        sys.exit(__doc__)
    code, name, native, locale = args[:4]
    if not re.fullmatch(r"[a-z]{2,3}", code):
        sys.exit("code must be 2-3 lower-case letters")
    base = os.path.join(root, "languages", code)
    if os.path.exists(base):
        sys.exit(f"{base} already exists")
    for sub in ("content/A1", "assets", "tests"):
        os.makedirs(os.path.join(base, sub))
    pack = {"id": code, "displayName": name, "nativeName": native, "ttsLocale": locale,
            "sttLocale": locale, "enabledLevels": ["A1"], "script": "latin", "direction": "ltr"}
    json.dump(pack, open(os.path.join(base, "pack.json"), "w"), indent=2); open(os.path.join(base, "pack.json"), "a").write("\n")
    json.dump({"categories": ["word_order", "spelling"]}, open(os.path.join(base, "taxonomy.json"), "w"), indent=2)
    json.dump({"topics": []}, open(os.path.join(base, "grammar-topics.json"), "w"), indent=2)
    open(os.path.join(base, "frequency-vocab.csv"), "w").write("lemma,rank\n")
    unit = {"id": f"{code}-a1-u01", "level": "A1", "title": "Stub unit", "language": code,
            "items": [{"type": "vocab", "target": "stub", "gloss": "stub"}], "assets": []}
    json.dump(unit, open(os.path.join(base, "content/A1/unit-01.json"), "w"), indent=2)
    open(os.path.join(base, "assets/LICENSES.md"), "w").write(f"# Asset licences for {code}\n\nOne line per file: path, source URL, licence.\n")
    if "--no-kotlin" not in argv:
        cls = name.replace(" ", "") + "LanguagePack"
        kt = f'''package com.example.domain.language

class {cls} : BaseLanguagePack() {{
  override val info = LanguageInfo(
    id = LanguageId("{code}"), displayName = "{name}", nativeName = "{native}",
    ttsLocale = "{locale}", sttLocale = "{locale}", enabledLevels = setOf(CefrLevel.A1),
  )
  override val errorCategories = listOf("word_order", "spelling")
}}
'''
        d = os.path.join(root, "core-model/src/main/java/com/example/domain/language")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, cls + ".kt"), "w").write(kt)
    print(f"created {base}; register the class in Languages.registry when ready")

if __name__ == "__main__":
    main(sys.argv[1:])
