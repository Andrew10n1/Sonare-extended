# Content sources and quality rules (Italian)

**Hard rule (Andrew, Dec 9 2026):** Italian learner content is human-authored only. No AI-written Italian text. Code, structure, UI and exercise mechanics are fine, but every Italian sentence in a unit must be a verbatim copy of a listed source. Enforced by `tools/content_lint.py` (source id, URL, licence, licence status, and verbatim-match checks for readings, exercise prompts and vocabulary examples).

Sonare-extended is for private use. Items carry `licenceStatus` (`open` or `unlicensed`). `tools/release_gate.py --public` fails if any unlicensed item exists, so such items can never ship in a public or sold build.

## What was deleted (Dec 9 2026)
All Italian units written earlier by the build agent: A1 units 1-12, A2 units 1-12, B1 unit 1 (readings, dialogues, vocabulary examples, grammar notes, exercise sentences). They remain only in git history (commits up to 74a7c7d / 1045ae1).

## Sources in use
| Level | Source | Licence | What it provides |
|---|---|---|---|
| A1, A2 | Tatoeba Italian sentences (bulk export, https://downloads.tatoeba.org/exports/) | CC BY 2.0 FR | Italian sentences by native-skill contributors (skill level 5), each with a human English translation |
| A1, A2 | Wiktionary via Wiktextract (https://kaikki.org/dictionary/Italian/) | CC BY-SA 4.0 | English glosses for vocabulary |
| A1, A2 | Word frequency list, OpenSubtitles-based (hermitdave/FrequencyWords) | MIT | Level fitting (data only, no learner text) |

## Selection and quality filters (per item)
1. Author is a Tatoeba contributor who declares Italian as native (level 5).
2. The sentence is also translated into at least one more language besides English (more contributors have read it).
3. Level fit by word frequency (A1: all words in the top 1200; A2: top 2500).
4. Form checks: capital start, final punctuation, no digits or odd characters, no obscure proper names, a blocklist of dark topics (death, war, crime).
5. Automated grammar check with the free LanguageTool API; any flagged sentence is rejected.
6. Topic keyword match, scoring that prefers questions and everyday statements, penalising negations and name-heavy sentences.

## Honest limits
- Tatoeba is a set of isolated sentences. Readings for A1 and A2 are therefore sentence sets on one topic, not continuous stories or dialogues. Real continuous texts need other sources (see plan).
- Native-author filtering and LanguageTool do not catch every error. A check found one agreement mistake that LanguageTool missed. No native speaker has reviewed this content yet. Residual error risk is real.
- Word glosses are the first Wiktionary senses. Some may not fit the sentence sense. The example sentence and its human translation sit next to each gloss to disambiguate.
- No grammar explanations yet: grammar notes were AI-written and are removed. A human source is needed (candidates: it.wikibooks, Italian school or institution material).
- Humour, culture and stories are thin at A1 and A2 because Tatoeba is plain by nature.

## Plan for variety (A2 to C1, in progress)
Short excerpts with source URL and licence status, from: Wikivoyage Italian (travel), Wikipedia Italian (culture, science), Wikisource (public domain literature, proverbs), Wikiquote Italian, news and magazines, blogs, forums, school and institution pages, RAI and other broadcaster pages. Respect robots.txt, no paywall or login bypass, no audio ripping from YouTube or Spotify. Selection criteria per item: natural and correct, fits the level, engaging (interesting topic, real stories, humour, culture), varied voice and format.

## Source access checks (robots.txt / terms, 2026-12-09)
- Rai (rainews.it, raiplaysound.it, raiplay.it): robots.txt forbids automated scraping, text and data mining without written permission. EXCLUDED from harvesting. Only manual links remain possible.
- Il Post, Internazionale: robots.txt allows normal crawling of articles, but their terms still restrict reuse. Private-use short excerpts only, tagged unlicensed.
- Wikivoyage, Wikibooks, Wikipedia (it): open (CC BY-SA), API use with a descriptive user agent and low rate.
