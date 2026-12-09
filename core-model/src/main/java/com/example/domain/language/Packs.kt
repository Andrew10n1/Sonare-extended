package com.example.domain.language

/** German reference pack: the Sonare C1 behaviour, kept as the equivalence baseline. */
class GermanLanguagePack : BaseLanguagePack() {
  override val info = LanguageInfo(
    id = LanguageId("de"), displayName = "German", nativeName = "Deutsch",
    ttsLocale = "de-DE", sttLocale = "de-DE", enabledLevels = setOf(CefrLevel.C1),
  )
  override val errorCategories = listOf("case", "word_order", "separable_verb", "connector", "preposition", "article")
}

/** Italian pack, skeleton: levels are enabled as content lands. */
class ItalianLanguagePack : BaseLanguagePack() {
  override val info = LanguageInfo(
    id = LanguageId("it"), displayName = "Italian", nativeName = "Italiano",
    ttsLocale = "it-IT", sttLocale = "it-IT", enabledLevels = setOf(CefrLevel.A1, CefrLevel.A2),
  )

  /** Italian elision: l'amico -> l + amico is kept as one token; lower-case with accents preserved. */
  override fun normalize(word: String): String = word.trim().lowercase().replace('\u2019', '\'')

  override val errorCategories = listOf(
    "article_gender_number", "articulated_preposition", "agreement", "verb_tense_choice",
    "congiuntivo", "clitic_pronoun", "ci_ne", "word_order", "spelling_accent",
  )
}

object Languages {
  val registry: LanguageRegistry = LanguageRegistry(listOf(GermanLanguagePack(), ItalianLanguagePack()))
}
