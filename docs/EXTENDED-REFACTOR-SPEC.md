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
