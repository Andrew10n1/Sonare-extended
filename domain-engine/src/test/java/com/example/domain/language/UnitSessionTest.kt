package com.example.domain.language

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class UnitSessionTest {
    private val ex = listOf(
        UnitExercise.Choice("q1", listOf("a", "b"), "a"),
        UnitExercise.Order("q2", "Mi chiamo Marco"),
    )

    @Test fun `correct answers finish the session with full score`() {
        val s = UnitSession(ex)
        assertTrue(s.answer("a")!!.correct)
        assertTrue(s.answer("mi chiamo marco.")!!.correct)
        assertTrue(s.isFinished); assertEquals(2, s.correctCount)
        assertNull(s.answer("x"))
    }

    @Test fun `a wrong answer is asked once more at the end`() {
        val s = UnitSession(ex)
        assertFalse(s.answer("b")!!.correct)
        assertEquals("q2", s.current!!.prompt)
        s.answer("Mi chiamo Marco")
        assertEquals("q1", s.current!!.prompt)
        s.answer("b")                       // wrong again: not requeued a second time
        assertTrue(s.isFinished)
        assertEquals(1, s.correctCount); assertEquals(4, s.answeredCount)
    }
}
