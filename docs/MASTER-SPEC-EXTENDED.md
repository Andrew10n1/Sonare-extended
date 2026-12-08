# Sonare Extended: master spec

Separate app from Sonare (german-c1-mastery, which stays untouched). Personal use only, not published.

## Scope
- Target language: Italian first. Levels A1, A2, B1, B2, C1.
- More languages later. German is kept only as the reference language pack while the core is refactored.
- UI language: English (assumed, change later if needed).
- All Italian photos and illustrations are new and Italian-appropriate. German app images are not reused.

## Rules
- Direct push to main, CI green on the merged commit. No pull requests.
- Distrust cached Gradle results. Tests must check behaviour, not only existence.
- Copyrighted source texts are fetched on the phone, never committed.
- Every image has a licence entry in docs/ASSET-LICENSES.md.

## Plan
- M0: seed, cleanup, new application id, CI baseline green.
- M1: language and level agnostic core (LanguageId, CefrLevel, LanguagePack, LevelConfig), German C1 behaves as before, Italian skeleton loads.
- M2: Italian A1 and A2 content, visuals, placement test. Then B1, B2, C1.
- M3: Italian speaking and pronunciation, diagnostics polish.
See docs/EXTENDED-REFACTOR-SPEC.md.
