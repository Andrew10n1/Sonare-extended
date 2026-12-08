# What each level needs: evidence for LevelConfig

Status: first pass, Dec 8 2026. Sources were found by search and read at abstract/snippet level, not as full papers. Where a number is English-based or comes from my design judgment, it is marked. Evidence grades: STRONG (meta-analysis or replicated), MODERATE (several studies or one meta-analysis with caveats), WEAK (single studies, theory, or extrapolation to Italian), DESIGN (our decision, no direct evidence).

## Sources
- S1 Nation (2006), How large a vocabulary is needed for reading and listening? CMLR 63(1). https://doi.org/10.3138/cmlr.63.1.59
- S2 Milton, vocabulary breadth across CEFR levels (EFL English, Greek learners). http://www.eurosla.org/monographs/EM01/211-232Milton.pdf
- S3 Van Zeeland & Schmitt (2013), Lexical coverage in L1 and L2 listening. https://www.norbertschmitt.co.uk/_files/ugd/5f2482_2d78a2e76a4148c5a7352a3cd8e80478.pdf
- S4 Cepeda et al. (2006), Distributed practice in verbal recall tasks, Psych Bulletin 132. https://doi.org/10.1037/0033-2909.132.3.354
- S5 Rowland (2014) and Yang et al. (2021), testing effect meta-analyses. https://pubmed.ncbi.nlm.nih.gov/33683913/
- S6 Settles & Meeder (2016), half-life regression. https://aclanthology.org/P16-1174.pdf
- S7 Li (2010), corrective feedback meta-analysis, Language Learning. https://doi.org/10.1111/j.1467-9922.2010.00561.x
- S8 Lyster & Ranta (1997), feedback and uptake. https://doi.org/10.1017/s0272263197001034 ; Lyster & Saito (2010), oral feedback meta-analysis. https://kazuyasaito.net/SSLA2010.pdf
- S9 Norris & Ortega (2000), effectiveness of L2 instruction. https://doi.org/10.1111/0023-8333.00136
- S10 Processing instruction reviews (VanPatten line). https://www.mdpi.com/2227-7102/16/2/295
- S11 Nakanishi (2015), extensive reading meta-analysis, TESOL Quarterly. https://doi.org/10.1002/tesq.157 ; Webb & Chang (2015), prior knowledge and ER vocabulary gains. https://www.cambridge.org/core/journals/studies-in-second-language-acquisition/article/abs/how-does-prior-word-knowledge-affect-vocabulary-learning-progress-in-an-extensive-reading-program/5BAD8743697C156BE3FD7E556FB42D94
- S12 Kalyuga (2007), expertise reversal effect. https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf
- S13 Dalman & Plonsky (2022), listening strategy instruction meta-analysis. https://journals.sagepub.com/doi/10.1177/13621688211072981 ; Vandergrift & Tafaghodtari (2010). https://doi.org/10.1111/j.1467-9922.2009.00559.x
- S14 Council of Europe (2020), CEFR Companion Volume descriptors. https://rm.coe.int/cefr-descriptors-2020-/16809ed2c7
- S15 Newton & Nation (2020), comprehension approach vs pushed output. https://www.taylorfrancis.com/chapters/mono/10.4324/9780429203114-8/learning-pushed-output-jonathan-newton-nation

## Design choices with evidence

1. Vocabulary targets per level (receptive lemmas, English-based): A1 under 1500, A2 1500-2500, B1 2750-3250, B2 3250-3750, C1 3750-4500 (S2). Grade: MODERATE for English, WEAK for Italian (no Italian figures found; we reuse the shape and calibrate with Italian frequency lists later). Used in LevelConfig.vocabTarget.
2. Text coverage: texts should have about 98% known words for unassisted reading, with lower coverage tolerated for guided or listening-with-support tasks (S1, S3). Grade: MODERATE (replicated, English; listening studies suggest similar or somewhat lower thresholds, check S3). Used as the reading gate: at A1/A2 we gate by known-word coverage rather than by word count; length grows with level (lengths are DESIGN).
3. Spaced retrieval for vocabulary and chunks: spacing and testing beat massed study and rereading (S4 spacing effect, S5 testing effect, g about 0.5 for quizzing vs restudy). Grade: STRONG. The best gap grows with the retention interval (S4), so schedules should key on target retention horizon, not a fixed ladder. Expanding vs fixed intervals showed no significant difference in S4 (tentative). Grade for expanding: WEAK. So per-item adaptive scheduling (S6 style) is a DESIGN choice, checked by simulation below.
4. Corrective feedback: it works (S7), prompts (nudging the learner to self-correct) outperform recasts especially on free-production measures (S8), and recasts are often not noticed as correction in beginners (S8, Lyster & Ranta). Grade: MODERATE-STRONG overall, level-specific split is WEAK. Design: A1-A2 explicit correction plus short rule (learners can't self-correct what they lack), B1-C1 prompt first (hint, then answer). Used in LevelConfig.feedbackStyle.
5. Grammar timing: instruction helps at all levels (S9); processing/structured input is a well-studied way to teach form-meaning links before production (S10, mixed evidence on extra benefit over production practice). Grade: MODERATE. Design: A1-A2 grammar through structured input and chunks first, production later; B1+ grammar via error-driven practice from the learner's own error categories.
6. Scaffolding fades with level: novices gain from worked examples and guidance, the benefit reverses with expertise (S12). Grade: MODERATE (cognitive load literature, not language-specific). Used for gloss, translation, audio-support and example density per level.
7. Extensive reading and input volume: extensive reading is effective for vocabulary and reading outcomes (S11). Beginner-specific effect sizes were not verified. Graded material at the learner's level matters, and prior vocabulary affects gains (S11 Webb & Chang). Grade: MODERATE for ER, WEAK for amounts. Daily input minutes per level are DESIGN values.
8. Listening: strategy and metacognitive instruction improves listening (S13); the effect sizes and level moderators were not read. Grade: MODERATE, level split WEAK. Design: A1-A2 short slow audio with repetition and text-after; B1-C1 natural speed, one listen first, then support.
9. Output: evidence for pushed output is mixed, and some authors argue speaking should follow substantial receptive experience (S15). Grade: WEAK. Design: A1 guided short output with sentence frames and shadowing, free production from B1.
10. Level descriptors: what each level can do comes from the CEFR Companion Volume (S14), used to name unit goals and placement items. Grade: STRONG as a standard, but it is a descriptive scale, not a learning-efficiency study.

## Weak points to be honest about
- Most vocabulary and coverage numbers are from English; Italian is morphologically richer (verb forms, clitics), so lemma-based targets may understate the work. Needs checking with an Italian frequency list.
- No level-specific effect sizes were read. The per-level splits for feedback, listening and output are theory-driven.
- Intervals, minutes per day and text lengths are DESIGN values to tune with real app logs.
- Sources were read at abstract level only.

## Simulation (tools/sim/srs_sim.py, results docs/research/srs-sim-results.json)
Learner model: 90 days, 30 simulated learners per level, 90%-recall-time memory model, assumed per-level parameters (assumptions, not data). Compared ladder 1-3-7-14-30, expanding x2.0 and x2.5, and per-item adaptive scheduling at target recall 0.9, 0.8, 0.7.
Mean recall of all learned words at day 90 (reviews per card in brackets):
- A1: ladder 0.53 (4.5), expand2.0 0.55, adaptive 0.9: 0.57 (4.8), adaptive 0.7: 0.53 (4.5)
- A2: ladder 0.69, adaptive 0.9: 0.71 (4.7)
- B1: ladder 0.80, adaptive 0.9: 0.82 (4.6), adaptive 0.8: 0.80 (4.3)
- B2: ladder 0.87, adaptive 0.9: 0.88, adaptive 0.8: 0.86 (4.1)
- C1: ladder 0.92 (4.7), adaptive 0.9: 0.94 (4.9), adaptive 0.8: 0.90 (4.0 reviews)
Reading of the results: per-item adaptive scheduling at 0.9 target is slightly best at every level (about 2-4 points over the ladder), which supports S6-style scheduling but the gap is small and depends on the assumed model. At higher levels a lower target (0.8) saves about 18% of reviews for about 3-4 points of recall, which suits time-limited advanced learners. At A1 the low-stability, high-forgetting model makes recall low for every strategy, which supports a smaller daily new-word budget and more first-day reviews. Treat this as a logic check, not as evidence.

## Resulting config
`config/levels.json` holds the per-level values. The engine reads it through LevelConfig (M1). Every field has an evidence tag so a later change can be traced.
