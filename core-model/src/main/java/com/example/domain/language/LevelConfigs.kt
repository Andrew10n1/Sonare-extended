package com.example.domain.language

/** Default per-level configuration. Mirrors config/levels.json (checked by a unit test). */
object LevelConfigs {
  private fun sc(l1: Boolean, tgt: Boolean, audio: Boolean, img: Boolean, worked: Boolean) =
    Scaffolding(glossL1 = l1, glossTarget = tgt, audioSupport = audio, images = img, workedExamples = worked)

  val all: Map<CefrLevel, LevelConfig> = listOf(
    LevelConfig(CefrLevel.A1, 0..1500, 8, 0.98, 40..150, 0.9, listOf(10, 60, 1440),
      FeedbackStyle.EXPLICIT_WITH_RULE, GrammarMode.STRUCTURED_INPUT_THEN_CHUNKS,
      sc(true, false, true, true, true), ListeningSpeed.SLOW, 3, true, OutputMode.FRAMES_AND_SHADOWING),
    LevelConfig(CefrLevel.A2, 1500..2500, 10, 0.98, 120..350, 0.9, listOf(10, 60, 1440),
      FeedbackStyle.EXPLICIT_WITH_RULE, GrammarMode.STRUCTURED_INPUT_THEN_SHORT_PRODUCTION,
      sc(true, false, true, true, true), ListeningSpeed.SLOW_TO_MEDIUM, 2, true, OutputMode.GUIDED_SHORT_ANSWERS),
    LevelConfig(CefrLevel.B1, 2750..3250, 12, 0.97, 300..600, 0.9, listOf(30, 1440),
      FeedbackStyle.PROMPT_THEN_ANSWER, GrammarMode.ERROR_DRIVEN_PRACTICE,
      sc(false, true, true, true, false), ListeningSpeed.NATURAL_SLOWED_OPTION, 1, true, OutputMode.FREE_SHORT_PRODUCTION),
    LevelConfig(CefrLevel.B2, 3250..3750, 12, 0.96, 450..900, 0.85, listOf(1440),
      FeedbackStyle.PROMPT_THEN_ANSWER, GrammarMode.ERROR_DRIVEN_PRACTICE,
      sc(false, true, false, false, false), ListeningSpeed.NATURAL, 1, false, OutputMode.FREE_PRODUCTION_WITH_FEEDBACK),
    LevelConfig(CefrLevel.C1, 3750..4500, 10, 0.95, 600..1250, 0.85, listOf(1440),
      FeedbackStyle.PROMPT_THEN_ANSWER, GrammarMode.ERROR_DRIVEN_PRACTICE,
      sc(false, false, false, false, false), ListeningSpeed.NATURAL, 1, false, OutputMode.FREE_PRODUCTION_WITH_FEEDBACK),
  ).associateBy { it.level }

  fun forLevel(level: CefrLevel): LevelConfig = all.getValue(level)
}
