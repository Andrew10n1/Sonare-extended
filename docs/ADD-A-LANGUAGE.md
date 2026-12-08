# Add a language (target: under one hour for a stub)

1. Run `tools/new-language.sh <code> "<Name>"`. It creates `languages/<code>/` with `pack.json`, `taxonomy.json`, `grammar-topics.json`, an empty `frequency-vocab.csv`, a stub A1 unit, and `XxLanguagePack.kt`.
2. Fill `pack.json`: display name, TTS/STT locale tags, enabled levels (subset of A1-C1).
3. Edit `XxLanguagePack.kt` only if the language needs tokenizer or normalisation rules beyond the default.
4. Add the error taxonomy and grammar topics for the language.
5. Add content under `languages/<code>/content/<level>/` and images under `languages/<code>/assets/` with licence entries. Never reference another language's assets.
6. Run `tools/content-lint languages/<code>`. Fix findings.
7. Push to main. CI job `language-packs` must be green. Then enable the language in the registry.

Status: this checklist is the target design. The tooling is built in milestone M1 (see EXTENDED-REFACTOR-SPEC.md, section I).
