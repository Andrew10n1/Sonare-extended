package com.example.domain.language

/** CEFR levels covered by the app. Extend only when content for a level exists. */
enum class CefrLevel(val code: String, val rank: Int) {
  A1("A1", 1), A2("A2", 2), B1("B1", 3), B2("B2", 4), C1("C1", 5);

  companion object {
    fun fromCode(code: String): CefrLevel? = entries.firstOrNull { it.code.equals(code, ignoreCase = true) }
  }
}

/** Stable language identifier: ISO 639-1 code such as "de" or "it". */
@JvmInline
value class LanguageId(val code: String) {
  init { require(code.length in 2..3 && code.all { it.isLowerCase() }) { "Invalid language code: $code" } }
  override fun toString(): String = code
}

/** What a learner works on: one language at one level. Progress is stored per track. */
data class LearningTrack(val language: LanguageId, val level: CefrLevel) {
  val key: String get() = "${language.code}-${level.code}"

  companion object {
    fun parse(key: String): LearningTrack? {
      val parts = key.split('-')
      if (parts.size != 2) return null
      val level = CefrLevel.fromCode(parts[1]) ?: return null
      return runCatching { LearningTrack(LanguageId(parts[0]), level) }.getOrNull()
    }
  }
}

enum class FeedbackStyle { EXPLICIT_WITH_RULE, PROMPT_THEN_ANSWER }
enum class GrammarMode { STRUCTURED_INPUT_THEN_CHUNKS, STRUCTURED_INPUT_THEN_SHORT_PRODUCTION, ERROR_DRIVEN_PRACTICE }
enum class ListeningSpeed { SLOW, SLOW_TO_MEDIUM, NATURAL_SLOWED_OPTION, NATURAL }
enum class OutputMode { FRAMES_AND_SHADOWING, GUIDED_SHORT_ANSWERS, FREE_SHORT_PRODUCTION, FREE_PRODUCTION_WITH_FEEDBACK }

data class Scaffolding(
  val glossL1: Boolean,
  val glossTarget: Boolean,
  val audioSupport: Boolean,
  val images: Boolean,
  val workedExamples: Boolean,
)

/**
 * Per-level engine settings. Values and their evidence are in docs/research/LEVEL-NEEDS.md
 * and config/levels.json. Language independent: a language pack may narrow it, not replace it.
 */
data class LevelConfig(
  val level: CefrLevel,
  val vocabTargetLemmas: IntRange,
  val newItemsPerDay: Int,
  val textKnownCoverage: Double,
  val readingWords: IntRange,
  val srsTargetRecall: Double,
  val firstReviewMinutes: List<Int>,
  val feedback: FeedbackStyle,
  val grammar: GrammarMode,
  val scaffolding: Scaffolding,
  val listeningSpeed: ListeningSpeed,
  val listeningRepeats: Int,
  val listeningTextAfter: Boolean,
  val output: OutputMode,
)

/** Static description of a language, normally read from languages/<code>/pack.json. */
data class LanguageInfo(
  val id: LanguageId,
  val displayName: String,
  val nativeName: String,
  val ttsLocale: String,
  val sttLocale: String,
  val enabledLevels: Set<CefrLevel>,
)
