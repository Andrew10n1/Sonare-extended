# Port log from Sonare (german-c1-mastery)

Sonare-extended was seeded from Sonare main cc5e295 (Dec 8 2026). Sonare is only read, never changed. Language-neutral improvements are ported here; German content stays out.

| Date | Sonare commit | What | Ported? |
|---|---|---|---|
| 2026-12-08 | cc5e295 | Seed baseline | yes (seed) |
| 2026-12-09 | cc5e295 | Checked, Sonare main unchanged | nothing to port |
| 2026-12-09 | cc5e295..b49a861 (26 commits) | CI retry also for 'Premature EOF' and failed SDK component installs (scripts/ci-gradle-retry.sh) | yes |
| 2026-12-09 | b49a861 | Error report (core-diagnostics ErrorLog/ErrorReport, local report with preview, share, save) | later: language-neutral, port once Italian UI path is stable |
| 2026-12-09 | b49a861 | SentenceLooper and podcast speed/loop controls | later: neutral player logic, needs Italian audio first |
| 2026-12-09 | b49a861 | Feed-health workflow, APK size/dex perf gate, local dev loop scripts | later: useful CI hygiene, low priority |
| 2026-12-09 | b49a861 | Gesprächspartner (AI conversation partner), free writing feedback on own text, grammar-pattern SRS (German catalog), Hören pool fix | no: German prompts and content. Ideas to redo for Italian later (conversation partner, own-text feedback) |

## 2026-12-09 12:25 CET: Sonare main fe49c28 (28 commits since b49a861)
Read-only review. Features landed, mostly WIP and German-labelled, so none ported yet:
- Progress charts (retention, listening minutes, estimated level): language-neutral, port candidate once Sonare stabilises (629561e).
- Weak-spot review queue (Schwachstellen): neutral logic, candidate.
- Daily path card, StreakPolicy, SessionLengthPlanner (b2ba360, marked uncompiled): candidate, wait for compiled version.
- My sources (own link/text reader with exercises): candidate, fits human-authored rule well.
- Word-level speaking feedback (WordAlignment): candidate.
- Whisper transcript cache, ErrorReport-style items: deferred.
Decision: wait for Sonare to settle (several commits say WIP or race fixes), then port in small batches with tests.
