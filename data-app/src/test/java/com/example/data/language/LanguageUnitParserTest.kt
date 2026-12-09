package com.example.data.language

import com.example.domain.language.CefrLevel
import com.example.domain.language.UnitExercise
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class LanguageUnitParserTest {
    private fun unitFiles(level: String = "A1"): List<File> {
        val dir = listOf(File("../languages/it/content/$level"), File("languages/it/content/$level")).first { it.exists() }
        return dir.listFiles { f -> f.name.endsWith(".json") }!!.sortedBy { it.name }
    }

    @Test fun `every shipped Italian A1 unit parses with exercises and vocabulary`() {
        val files = unitFiles()
        assertTrue(files.size >= 5)
        for (f in files) {
            val u = LanguageUnitParser.parse(f.readText())
            assertNotNull("${f.name} must parse", u)
            u!!
            assertEquals("it", u.track.language.code)
            assertEquals(CefrLevel.A1, u.track.level)
            assertTrue("${f.name} vocab", u.vocab.size >= 15)
            assertTrue("${f.name} exercises", u.exercises.size >= 5)
            for (e in u.exercises) {
                if (e is UnitExercise.Choice) assertTrue(e.answer in e.options)
                if (e is UnitExercise.Gap) assertTrue(e.answer in e.options)
            }
        }
    }

    @Test fun `every shipped Italian A2 unit parses at level A2 with a longer reading`() {
        val files = unitFiles("A2")
        assertEquals(12, files.size)
        for (f in files) {
            val u = LanguageUnitParser.parse(f.readText())
            assertNotNull("${f.name} must parse", u)
            u!!
            assertEquals(CefrLevel.A2, u.track.level)
            assertTrue("${f.name} reading >= 120 words", u.reading!!.text.split(Regex("\\s+")).size >= 120)
            assertTrue("${f.name} exercises", u.exercises.size >= 5)
        }
    }

    @Test fun `unit one reading is attributed and vocabulary glossed`() {
        val u = LanguageUnitParser.parse(unitFiles().first().readText())!!
        assertEquals("own work", u.reading!!.licence)
        assertTrue(u.vocab.any { it.target == "ciao" && it.gloss.startsWith("hi") })
    }

    @Test fun `malformed units are rejected not thrown`() {
        assertNull(LanguageUnitParser.parse("not json"))
        assertNull(LanguageUnitParser.parse("{\"id\":\"x\",\"language\":\"it\",\"level\":\"Z9\"}"))
        assertNull(LanguageUnitParser.parse("{\"id\":\"x\",\"language\":\"it\",\"level\":\"A1\",\"exercises\":[{\"type\":\"choice\",\"prompt\":\"p\",\"options\":[\"a\",\"b\"],\"answer\":\"c\"}]}"))
    }
}
