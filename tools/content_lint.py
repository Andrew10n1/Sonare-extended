#!/usr/bin/env python3
"""Validate language packs under languages/. Exit 1 on any finding.
Checks: pack.json fields, enabled levels are A1..C1, content units match their language and level,
no unit references another language's assets, every asset has a licence line, taxonomy/topics parse."""
import json, os, sys, glob

LEVELS = ["A1", "A2", "B1", "B2", "C1"]
REQ = ["id", "displayName", "nativeName", "ttsLocale", "sttLocale", "enabledLevels"]

def level_cfg(root):
    try: return json.load(open(os.path.join(root, "config", "levels.json")))["levels"]
    except Exception: return {}

STATUSES = {"open", "unlicensed"}

def check_provenance(path, unit):
    """HARD RULE (Andrew, Dec 9 2026): Italian content is human-authored only. Every Italian sentence in a unit must
    be a verbatim copy of a listed source with URL, licence and licence status. No AI-written learner text."""
    out = []
    if not (unit.get("exercises") or unit.get("reading") or unit.get("vocab")): return out   # structural stub, no learner text
    q = unit.get("quality", {})
    if q.get("humanAuthored") is not True: out.append(f"{path}: quality.humanAuthored must be true")
    if unit.get("grammarNote"): out.append(f"{path}: grammarNote text must come from a human source; none allowed until sourced")
    src = {s.get("id"): s for s in unit.get("sources", [])}
    if not src: out.append(f"{path}: no sources")
    for s in src.values():
        for k in ("id", "type", "url", "text", "licence", "licenceStatus", "retrieved"):
            if not s.get(k): out.append(f"{path}: source {s.get('id')} missing {k}")
        if s.get("licenceStatus") not in STATUSES: out.append(f"{path}: source {s.get('id')} licenceStatus must be open or unlicensed")
        if s.get("type") != "tatoeba" and len(s.get("text", "").split()) > 120:
            out.append(f"{path}: source {s.get('id')} excerpt too long (short excerpts only)")
    texts = {s.get("text") for s in src.values()}
    for line in (unit.get("reading") or {}).get("text", "").split("\n"):
        if line.strip() and line not in texts: out.append(f"{path}: reading line is not a verbatim source text: {line[:50]}")
    for i, ex in enumerate(unit.get("exercises", [])):
        sid = ex.get("sourceId")
        if sid not in src: out.append(f"{path}: exercise {i} has no valid sourceId"); continue
        base = ex["prompt"].replace("____", ex["answer"]) if ex.get("type") == "gap" else ex["prompt"]
        if base != src[sid]["text"]: out.append(f"{path}: exercise {i} text is not the source sentence")
        if ex.get("type") == "choice" and ex["answer"] != src[sid].get("translation"):
            out.append(f"{path}: exercise {i} answer is not the source translation")
    for v in unit.get("vocab", []):
        if not v.get("source") or v.get("licenceStatus") not in STATUSES: out.append(f"{path}: vocab {v.get('it')} needs source and licenceStatus")
        if v.get("exampleSourceId") not in src: out.append(f"{path}: vocab {v.get('it')} example not from a listed source")
    return out

def check_unit(path, unit, lv):
    out = []
    root = path.split("languages/")[0] or "."
    cfg = level_cfg(root).get(lv)
    text = (unit.get("reading") or {}).get("text")
    if text and cfg:
        n = len(text.split())
        lo, hi = cfg["readingWords"]
        if not (lo <= n <= hi): out.append(f"{path}: reading has {n} words, level {lv} allows {lo}-{hi}")
        if not unit["reading"].get("source") or not unit["reading"].get("licence") or unit["reading"].get("licenceStatus") not in STATUSES:
            out.append(f"{path}: reading needs source and licence")
        vocab = " ".join(v["it"] if "it" in v else "" for v in unit.get("vocab", [])).lower()
    out += check_provenance(path, unit)
    for i, ex in enumerate(unit.get("exercises", [])):
        if "answer" not in ex: out.append(f"{path}: exercise {i} has no answer")
        if ex.get("type") in ("choice", "gap") and ex.get("answer") not in ex.get("options", []):
            out.append(f"{path}: exercise {i} answer not in options")
    for i, ex in enumerate(unit.get("grammarNote", {}).get("structuredInput", [])):
        if ex.get("answer") not in ex.get("options", []): out.append(f"{path}: structured input {i} answer not in options")
    return out

def lint(root):
    errs = []
    langs = sorted(d for d in glob.glob(os.path.join(root, "languages", "*")) if os.path.isdir(d))
    if not langs:
        errs.append("no languages found")
    for d in langs:
        code = os.path.basename(d)
        pj = os.path.join(d, "pack.json")
        if not os.path.exists(pj):
            if code == "de": continue   # reference language, content lives in the app module for now
            errs.append(f"{code}: missing pack.json"); continue
        try: pack = json.load(open(pj))
        except Exception as e: errs.append(f"{code}: pack.json invalid: {e}"); continue
        for k in REQ:
            if k not in pack: errs.append(f"{code}: pack.json missing {k}")
        if pack.get("id") != code: errs.append(f"{code}: pack.json id mismatch")
        for lv in pack.get("enabledLevels", []):
            if lv not in LEVELS: errs.append(f"{code}: unknown level {lv}")
        for f in ("taxonomy.json", "grammar-topics.json"):
            p = os.path.join(d, f)
            if os.path.exists(p):
                try: json.load(open(p))
                except Exception as e: errs.append(f"{code}: {f} invalid: {e}")
        lic = os.path.join(d, "assets", "LICENSES.md")
        lic_text = open(lic).read() if os.path.exists(lic) else ""
        for u in glob.glob(os.path.join(d, "content", "*", "*.json")):
            lv = os.path.basename(os.path.dirname(u))
            try: unit = json.load(open(u))
            except Exception as e: errs.append(f"{u}: invalid json: {e}"); continue
            if lv not in LEVELS: errs.append(f"{u}: level folder {lv} unknown")
            if unit.get("language") != code: errs.append(f"{u}: language field != {code}")
            if unit.get("level") != lv: errs.append(f"{u}: level field != folder {lv}")
            errs += check_unit(u, unit, lv)
            for a in unit.get("assets", []):
                if not a.startswith(f"languages/{code}/assets/"):
                    errs.append(f"{u}: asset {a} is outside languages/{code}/assets/")
                elif os.path.basename(a) not in lic_text:
                    errs.append(f"{u}: asset {a} has no licence line")
                elif not os.path.exists(os.path.join(root, a)):
                    errs.append(f"{u}: asset {a} missing")
    return errs

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    errs = lint(root)
    for e in errs: print("LINT:", e)
    print(f"{len(errs)} finding(s)")
    sys.exit(1 if errs else 0)
