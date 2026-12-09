package com.example.domain.language

/** One word or phrase to learn: target-language form and the learner-language gloss. */
data class VocabItem(val target: String, val gloss: String)

data class ReadingText(val title: String, val text: String, val source: String, val licence: String)

/** Multiple choice used for structured input (grammar through meaning). */
data class ChoicePrompt(val prompt: String, val options: List<String>, val answer: String)

data class GrammarNote(val title: String, val structuredInput: List<ChoicePrompt>)

sealed interface UnitExercise {
  val prompt: String
  val answer: String
  data class Choice(override val prompt: String, val options: List<String>, override val answer: String) : UnitExercise
  data class Gap(override val prompt: String, val options: List<String>, override val answer: String) : UnitExercise
  data class Order(override val prompt: String, override val answer: String) : UnitExercise
}

/** A language-neutral unit. Italian A1 units are the first producers (languages/it/content/A1). */
data class LanguageUnit(
  val id: String,
  val track: LearningTrack,
  val title: String,
  val canDo: String,
  val vocab: List<VocabItem>,
  val reading: ReadingText?,
  val grammarNote: GrammarNote?,
  val exercises: List<UnitExercise>,
  val assets: List<String>,
)
