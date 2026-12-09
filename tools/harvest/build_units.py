#!/usr/bin/env python3
"""Builds unit files from human-authored sources only (see docs/research/CONTENT-SOURCES.md).
Italian text is copied verbatim from Tatoeba (native contributors). English glosses come from
en.wiktionary definitions (human-written). Topic keywords below are search terms, not learner text.
Usage: build_units.py A1|A2 [unit-number...]"""
import html, json, os, random, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import tatoeba as T

TOPICS = json.load(open(os.path.join(os.path.dirname(__file__), "topics.json")))
UA = {"User-Agent": "Sonare-extended-content-builder/1.0 (private study app; contact via GitHub Andrew10n1)"}
WT_CACHE = os.path.join(T.CACHE, "wiktionary.json")
today = "2026-12-09"

def wiktionary(word, cache):
    """English gloss from the Wiktionary dump (kaikki.org / Wiktextract, CC BY-SA 4.0). Run kaikki_glosses.py first."""
    return cache.get(word)

def content_words(text, rank):
    out = []
    for t in T.tokens(text):
        if t in T.NAMES or "'" in t: continue
        if len(t) >= 4 and T.word_rank(rank, t) > 80: out.append(t)
    return out

def score(s, hits, rng):
    toks = T.tokens(s["it"])
    sc = 2.0 * len(hits)
    if "non" in toks: sc -= 2.5
    if any(n in toks for n in ("tom", "mary")): sc -= 3
    sc += 0.7 * min(s.get('nlang', 1) - 2, 4)   # more translations = more contributors have read it
    if 5 <= len(toks) <= 8: sc += 1
    if s["it"].endswith("?"): sc += 1.0      # questions and dialogue turns are more natural to practise
    return sc + rng.random()

def pick(level, topic, sents, rank, rng, target_words, max_sent):
    kws = topic["keywords"]
    def kw_hits(s):
        toks = T.tokens(s["it"])
        return {k for k in kws if any(t == k or (len(k) >= 4 and t.startswith(k)) for t in toks)}
    cands = [s for s in sents if kw_hits(s)]
    cands.sort(key=lambda s: -score(s, kw_hits(s), rng))
    chosen, seen_kw, seen_words, words = [], set(), set(), 0
    for gain in ("kw", "words"):
        for s in cands[:4000]:
            if s in chosen or words >= target_words or len(chosen) >= max_sent: continue
            new_kw = kw_hits(s) - seen_kw
            cw = set(content_words(s["it"], rank)) - seen_words
            if (gain == "kw" and new_kw) or (gain == "words" and len(cw) >= 2):
                chosen.append(s); seen_kw |= kw_hits(s); seen_words |= set(content_words(s["it"], rank))
                words += len(T.tokens(s["it"]))
    return chosen, words

def lt_flagged(sentences):
    """Indexes of sentences that LanguageTool (free public API, Italian rules) flags with any issue."""
    text = "\n".join(sentences)
    data = urllib.parse.urlencode({"language": "it", "text": text}).encode()
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://api.languagetool.org/v2/check", data=data, headers=UA), timeout=30) as r:
                matches = json.load(r)["matches"]
            starts, pos = [], 0
            for t in sentences: starts.append(pos); pos += len(t) + 1
            bad = set()
            for m in matches:
                if m["rule"]["id"] in ("UPPERCASE_SENTENCE_START", "WHITESPACE_RULE"): continue
                for i in range(len(sentences) - 1, -1, -1):
                    if m["offset"] >= starts[i]: bad.add(i); break
            time.sleep(4)
            return bad
        except Exception:
            time.sleep(10 * (attempt + 1))
    return set(range(len(sentences)))  # API unavailable: reject rather than trust unchecked text

def build(level, num):
    topic = TOPICS[level][num - 1]
    sents, rank = build.cache
    rules = T.LEVEL_RULES[level]
    pool = [s for s in sents if T.fits(s["it"], rank, **rules)]
    rng = random.Random(f"{level}-{num}")
    target = {"A1": 52, "A2": 138, "B1": 310}[level]
    max_sent = {"A1": 10, "A2": 26, "B1": 40}[level]
    banned = set()
    for _ in range(4):
        chosen, words = pick(level, topic, [x for x in pool if x["id"] not in banned], rank, rng, target, max_sent)
        bad = lt_flagged([x["it"] for x in chosen])
        if not bad: break
        banned |= {chosen[i]["id"] for i in bad}
    else:
        raise SystemExit(f"{level} unit {num}: could not get a grammar-clean set")
    # vocab: content words from chosen sentences, keywords first
    wcache = json.load(open(os.path.join(T.CACHE, "glosses.json")))
    cand_words = []
    for s in chosen:
        for w in content_words(s["it"], rank):
            if w not in cand_words: cand_words.append(w)
    cand_words.sort(key=lambda w: (0 if any(w.startswith(k) for k in topic["keywords"]) else 1, T.word_rank(rank, w)))
    vocab = []
    for w in cand_words:
        g = wiktionary(w, wcache)
        ex = next((x for x in chosen if w in T.tokens(x["it"])), None)
        if g and g.count('(') == g.count(')') and ex: vocab.append({"it": w, "en": g, "example": ex["it"], "exampleEn": ex["en"], "exampleSourceId": "tat-" + ex["id"], "source": "https://en.wiktionary.org/wiki/" + urllib.parse.quote(w) + "#Italian", "licence": "CC BY-SA 4.0", "licenceStatus": "open"})
        if len(vocab) >= 18: break
    rng2 = random.Random(f"ex-{level}-{num}")
    vw = [v["it"] for v in vocab]
    exercises = []
    for s in chosen:
        in_s = [w for w in vw if w in T.tokens(s["it"])]
        if not in_s or len(exercises) >= 8: continue
        tgt = in_s[0]
        pat = re.compile(r"\b" + re.escape(tgt) + r"\b", re.I)
        m = pat.search(s["it"])
        if not m: continue
        others = [w for w in vw if w != tgt and abs(len(w) - len(tgt)) <= 3]
        if len(others) < 2: continue
        shown = m.group(0)
        fix = (lambda w: w[:1].upper() + w[1:]) if shown[:1].isupper() else (lambda w: w)
        opts = [shown] + [fix(o) for o in rng2.sample(others, 2)]; rng2.shuffle(opts)
        exercises.append({"type": "gap", "prompt": s["it"][:m.start()] + "____" + s["it"][m.end():], "options": opts, "answer": shown, "sourceId": "tat-" + s["id"]})
    others_en = [s["en"] for s in chosen]
    for s in rng2.sample(chosen, min(4, len(chosen))):
        wrong = [e for e in others_en if e != s["en"]]
        if len(wrong) < 2: continue
        opts = [s["en"]] + rng2.sample(wrong, 2); rng2.shuffle(opts)
        exercises.append({"type": "choice", "prompt": s["it"], "options": opts, "answer": s["en"], "sourceId": "tat-" + s["id"]})
    sources = [{"id": "tat-" + s["id"], "type": "tatoeba", "text": s["it"], "translation": s["en"], "url": "https://tatoeba.org/en/sentences/show/" + s["id"], "author": s["author"],
                "licence": T.LICENCE, "licenceStatus": "open", "retrieved": today, "translationUrl": "https://tatoeba.org/en/sentences/show/" + s["en_id"]} for s in chosen]
    unit = {
        "id": f"it-{level.lower()}-u{num:02d}", "language": "it", "level": level,
        "title": topic["title"], "canDo": topic["canDo"],
        "vocab": vocab,
        "reading": {"title": topic["title"], "text": "\n".join(s["it"] for s in chosen),
                    "source": "Tatoeba, native-contributed sentences (per-sentence ids, authors in sources)", "licence": T.LICENCE,
                    "licenceStatus": "open", "kind": "sentence-set"},
        "translations": {"tat-" + s["id"]: s["en"] for s in chosen},
        "sources": sources,
        "exercises": exercises,
        "quality": {"humanAuthored": True, "selection": "native-author filter, level word-frequency filter, topic keywords, automated grammar check", "nativeReview": "none yet"},
    }
    return unit

if __name__ == "__main__":
    level = sys.argv[1]
    nums = [int(x) for x in sys.argv[2:]] or list(range(1, len(TOPICS[level]) + 1))
    build.cache = T.load()
    out = os.path.join(os.path.dirname(__file__), "..", "..", "languages", "it", "content", level)
    os.makedirs(out, exist_ok=True)
    for n in nums:
        u = build(level, n)
        json.dump(u, open(os.path.join(out, f"unit-{n:02d}.json"), "w"), ensure_ascii=False, indent=2)
        print(u["id"], len(u["sources"]), "sentences,", len(u["vocab"]), "vocab,", len(u["exercises"]), "exercises,", len(u["reading"]["text"].split()), "words")
