# Refactor spec: language and level agnostic core

A. core-model: LanguageId (de, it), CefrLevel (A1..C1), LearningTrack(language, level). Content items, progress, SRS cards and diagnostics carry both. Room migration defaults to de + C1.
B. LanguagePack interface: locale tags for TTS/STT, tokenizer and normalisation (Italian elision and clitics), error taxonomy, vocabulary frequency source, grammar topic tree. Packs: de (port of current), it (new).
C. German-shaped constants (cases, V2 word order, separable verbs) move into the de pack. Italian taxonomy: articulated prepositions, agreement, congiuntivo, passato prossimo vs imperfetto, clitic pronouns, ci/ne.
D. LevelConfig per level as data: reading length gate, vocabulary budget, scaffolding, exercise mix, pass thresholds.
E. Content as versioned data packs: content/<lang>/<level>/... with schema, licence and source metadata, quality gate per pack in CI.
E2. Visuals as per-language asset packs: assets/<lang>/..., referenced by id. CI fails if an Italian item references an asset under assets/de. Missing Italian image shows a neutral placeholder and is flagged.
F. Placement test per language from fixed item banks tagged by level.
G. UI: language and level pickers, separate progress per track.
H. Gate: German C1 pack passes the existing unit tests unchanged. New schema and level-gate tests per pack. Emulator smoke for the Italian path.

## I. Top design priority: adding a language must be fast
Success test: a stub third language is added in under one hour and CI proves it loads.

Structure:
- `languages/<lang>/` is the whole language: `pack.json` (id, display name, locale tags for TTS and STT, script, direction, enabled levels), `taxonomy.json` (error categories), `grammar-topics.json`, `frequency-vocab.csv`, `content/<level>/...`, `assets/` (own images, licence entries), `tests/`.
- Code per language is one small Kotlin class `XxLanguagePack : LanguagePack` that only holds behaviour data cannot express (tokenizer rules, normalisation, elision/clitic handling). Defaults in `BaseLanguagePack` cover whitespace tokenizers.
- Packs are discovered through one registry (`LanguageRegistry`), not hand-wired in UI or engine code. Engine, UI and storage read only LanguagePack and LevelConfig.
- Generator tooling (`tools/new-language.sh <code> "<Name>"`) scaffolds the folder, a stub class, a stub A1 unit and registers the language. `tools/content-lint` validates a pack: schema, level gates, licence entries, no cross-language asset references.
- CI job `language-packs`: loads every pack in `languages/`, plus a generated throwaway stub language (`zz`), and checks registry load, schema, level config, one stub exercise runs through the engine. A new language that fails the checklist fails CI.
- Checklist for a new language lives in `docs/ADD-A-LANGUAGE.md`.
