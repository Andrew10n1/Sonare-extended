#!/usr/bin/env python3
"""Select human-authored Italian sentences from Tatoeba exports (free, CC BY 2.0 FR, native-contributed).
Downloads the official bulk exports (no scraping) into a cache dir. A sentence qualifies only if
 - its author is listed in user_languages with Italian skill level 5 (native) on Tatoeba,
 - it has a human English translation link,
 - it fits the level by word frequency (OpenSubtitles frequency list, hermitdave/FrequencyWords, MIT),
 - it passes basic form checks (ends with punctuation, sane length, no digits/odd chars).
Nothing here writes Italian text: sentences are copied verbatim with id, author and licence."""
import bz2, csv, os, re, sys, urllib.request

CACHE = os.environ.get("HARVEST_CACHE", os.path.expanduser("~/work/data"))
BASE = "https://downloads.tatoeba.org/exports/"
LINK_LANGS = ["deu", "fra", "spa", "por", "rus", "nld", "pol", "tur", "jpn"]
FILES = {
    "ita_sentences_detailed.tsv.bz2": BASE + "per_language/ita/ita_sentences_detailed.tsv.bz2",
    "eng_sentences_detailed.tsv.bz2": BASE + "per_language/eng/eng_sentences_detailed.tsv.bz2",
    "ita-eng_links.tsv.bz2": BASE + "per_language/ita/ita-eng_links.tsv.bz2",
    **{f"ita-{l}_links.tsv.bz2": BASE + f"per_language/ita/ita-{l}_links.tsv.bz2" for l in LINK_LANGS},
    "user_languages.tar.bz2": BASE + "user_languages.tar.bz2",
    "it_50k.txt": "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/it/it_50k.txt",
}
LICENCE = "CC BY 2.0 FR"
TOKEN = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.UNICODE)
NAMES = {"tom", "mary", "maria", "john", "marco", "luca", "giulia", "anna", "paolo", "sara", "mario", "giovanni", "boston", "tokyo", "gesù", "dio"}

def fetch():
    os.makedirs(CACHE, exist_ok=True)
    for name, url in FILES.items():
        p = os.path.join(CACHE, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve(url, p)
    if not os.path.exists(os.path.join(CACHE, "user_languages.csv")):
        import tarfile
        tarfile.open(os.path.join(CACHE, "user_languages.tar.bz2")).extractall(CACHE)

def load():
    fetch()
    native = set()
    for row in csv.reader(open(os.path.join(CACHE, "user_languages.csv"), encoding="utf-8"), delimiter="\t"):
        if len(row) >= 3 and row[0] == "ita" and row[1] == "5": native.add(row[2])
    rank = {}
    for i, line in enumerate(open(os.path.join(CACHE, "it_50k.txt"), encoding="utf-8")):
        w = line.split()[0].lower()
        rank.setdefault(w, i + 1)
    eng = {}
    for line in bz2.open(os.path.join(CACHE, "eng_sentences_detailed.tsv.bz2"), "rt", encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3: eng[p[0]] = p[2]
    links = {}
    for line in bz2.open(os.path.join(CACHE, "ita-eng_links.tsv.bz2"), "rt", encoding="utf-8"):
        a, b = line.split()[:2]
        if b in eng and a not in links: links[a] = (b, eng[b])
    langs = {}
    for l in LINK_LANGS:
        for line in bz2.open(os.path.join(CACHE, f"ita-{l}_links.tsv.bz2"), "rt", encoding="utf-8"):
            langs.setdefault(line.split()[0], set()).add(l)
    sents = []
    for line in bz2.open(os.path.join(CACHE, "ita_sentences_detailed.tsv.bz2"), "rt", encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 4 or p[3] not in native or p[0] not in links: continue
        if len(langs.get(p[0], ())) < 1: continue  # also translated into another language: seen by more contributors
        sents.append({"id": p[0], "nlang": 1 + len(langs[p[0]]), "it": p[2], "author": p[3], "en_id": links[p[0]][0], "en": links[p[0]][1]})
    return sents, rank

def tokens(text):
    return [t.lower().replace("’", "'") for t in TOKEN.findall(text)]

def word_rank(rank, t):
    if t in rank: return rank[t]
    if "'" in t:  # l'acqua -> acqua
        return rank.get(t.split("'")[-1], 10**6)
    return 10**6

def form_ok(text):
    if not (text[0].isupper() and text[-1] in ".?!"): return False
    if re.search(r"[0-9@#/\\<>_\[\]{}|*=+~]", text): return False
    if "  " in text or text.count('"') % 2: return False
    return True

DARK = {"morto", "morta", "morte", "morti", "morire", "muore", "morì", "uccid", "ucciso", "uccisa", "assassin", "guerra", "suicid", "cadavere", "sangue", "stupr", "terror", "bomba", "arrestat", "prigione", "cancro", "funerale", "droga", "cocaina", "odio", "ammazz", "pistola", "sparato", "ferito", "incidente"}

def has_dark(text):
    toks = tokens(text)
    return any(t == d or (len(d) >= 5 and t.startswith(d)) for t in toks for d in DARK)

def proper_nouns_ok(text, rank):
    """Reject sentences naming obscure people or places mid-sentence (Tatoeba is full of 'Jack', 'Boston')."""
    words = TOKEN.findall(text)
    for i, w in enumerate(words[1:], 1):
        if w[0].isupper() and rank.get(w.lower(), 10**6) > 3000 and w.lower() not in NAMES - {"tom", "mary"}:
            return False
    return True

def fits(text, rank, max_rank, min_w, max_w, allow_unknown=0):
    toks = tokens(text)
    if not (min_w <= len(toks) <= max_w): return False
    unknown = 0
    for i, t in enumerate(toks):
        if t in NAMES: continue
        if word_rank(rank, t) > max_rank:
            unknown += 1
    return unknown <= allow_unknown and form_ok(text) and not has_dark(text) and proper_nouns_ok(text, rank)

LEVEL_RULES = {  # max word rank, min/max words, tolerated unknown words
    "A1": dict(max_rank=1200, min_w=3, max_w=9, allow_unknown=0),
    "A2": dict(max_rank=2500, min_w=5, max_w=13, allow_unknown=0),
    "B1": dict(max_rank=5000, min_w=7, max_w=18, allow_unknown=1),
}
