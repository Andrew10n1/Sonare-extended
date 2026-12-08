package com.example.domain.language

/**
 * Everything language specific the engine needs. A new language is mostly a data folder
 * (languages/<code>/) plus a small subclass of [BaseLanguagePack]. See docs/ADD-A-LANGUAGE.md.
 */
interface LanguagePack {
  val info: LanguageInfo

  /** Split text into word tokens for coverage and vocabulary logic. */
  fun tokenize(text: String): List<String>

  /** Lower-case, strip decoration so two spellings of one word compare equal. */
  fun normalize(word: String): String

  /** Error categories used for feedback and error-driven practice. */
  val errorCategories: List<String>

  /** Level config for this language, defaults to the shared per-level config. */
  fun levelConfig(level: CefrLevel): LevelConfig = LevelConfigs.forLevel(level)
}

/** Default behaviour: whitespace/punctuation tokenizer, lower-casing normaliser. */
abstract class BaseLanguagePack : LanguagePack {
  override fun tokenize(text: String): List<String> =
    text.split(Regex("[^\\p{L}\\p{M}'\u2019-]+")).map { it.trim('\'', '\u2019', '-') }.filter { it.isNotEmpty() }

  override fun normalize(word: String): String = word.trim().lowercase()
}

class LanguageRegistry(packs: List<LanguagePack>) {
  private val byId: Map<LanguageId, LanguagePack> = packs.associateBy { it.info.id }

  init { require(byId.size == packs.size) { "Duplicate language ids in registry" } }

  val languages: List<LanguageInfo> get() = byId.values.map { it.info }

  fun get(id: LanguageId): LanguagePack? = byId[id]

  fun require(id: LanguageId): LanguagePack = byId[id] ?: error("Language not registered: $id")

  fun tracks(): List<LearningTrack> =
    byId.values.flatMap { p -> p.info.enabledLevels.sortedBy { it.rank }.map { LearningTrack(p.info.id, it) } }
}
