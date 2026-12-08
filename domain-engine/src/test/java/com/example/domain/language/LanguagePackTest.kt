package com.example.domain.language

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class LanguagePackTest {
  /** Stub language used to prove a new language loads with almost no code (docs/ADD-A-LANGUAGE.md). */
  private class StubPack : BaseLanguagePack() {
    override val info = LanguageInfo(LanguageId("zz"), "Stub", "Stub", "zz-ZZ", "zz-ZZ", setOf(CefrLevel.A1, CefrLevel.A2))
    override val errorCategories = listOf("stub")
  }

  @Test fun `stub language registers and exposes its tracks`() {
    val reg = LanguageRegistry(listOf(StubPack()))
    assertNotNull(reg.get(LanguageId("zz")))
    assertEquals(listOf("zz-A1", "zz-A2"), reg.tracks().map { it.key })
  }

  @Test fun `built in registry has German and Italian`() {
    val ids = Languages.registry.languages.map { it.id.code }.toSet()
    assertEquals(setOf("de", "it"), ids)
  }

  @Test fun `track keys round trip and reject garbage`() {
    val t = LearningTrack(LanguageId("it"), CefrLevel.B1)
    assertEquals(t, LearningTrack.parse(t.key))
    assertNull(LearningTrack.parse("it"))
    assertNull(LearningTrack.parse("it-Z9"))
  }

  @Test fun `duplicate language ids are rejected`() {
    val failed = runCatching { LanguageRegistry(listOf(StubPack(), StubPack())) }.isFailure
    assertTrue(failed)
  }

  @Test fun `italian tokenizer keeps elision and accents`() {
    val it = ItalianLanguagePack()
    assertEquals(listOf("l'amico", "\u00e8", "qui"), it.tokenize("L'amico \u00e8 qui!").map { it.lowercase() }.map { w -> w })
    assertEquals("citt\u00e0", it.normalize("Citt\u00e0"))
  }

  @Test fun `level configs cover every level and grow in the expected direction`() {
    assertEquals(CefrLevel.entries.toSet(), LevelConfigs.all.keys)
    val a1 = LevelConfigs.forLevel(CefrLevel.A1); val c1 = LevelConfigs.forLevel(CefrLevel.C1)
    assertTrue(a1.scaffolding.glossL1 && !c1.scaffolding.glossL1)
    assertTrue(a1.readingWords.last < c1.readingWords.last)
    assertTrue(a1.textKnownCoverage > c1.textKnownCoverage)
  }

  @Test fun `kotlin defaults match config levels json`() {
    val json = listOf(File("../config/levels.json"), File("config/levels.json")).first { it.exists() }.readText()
    for ((level, cfg) in LevelConfigs.all) {
      val block = json.substringAfter("\"${level.code}\": {").substringBefore("\"srs\"")
      assertTrue("$level newItemsPerDay", Regex("\"newItemsPerDay\": ${cfg.newItemsPerDay},").containsMatchIn(block))
      assertTrue("$level vocab", Regex("\"vocabTargetLemmas\": \\[${cfg.vocabTargetLemmas.first}, ${cfg.vocabTargetLemmas.last}\\]").containsMatchIn(block))
      assertTrue("$level words", Regex("\"readingWords\": \\[${cfg.readingWords.first}, ${cfg.readingWords.last}\\]").containsMatchIn(block))
    }
  }
}
