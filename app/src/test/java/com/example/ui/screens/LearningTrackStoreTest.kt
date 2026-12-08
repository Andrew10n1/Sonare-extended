package com.example.ui.screens

import android.content.Context
import com.example.domain.language.CefrLevel
import com.example.domain.language.LanguageId
import com.example.domain.language.LearningTrack
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment

@RunWith(RobolectricTestRunner::class)
class LearningTrackStoreTest {
    private lateinit var context: Context

    @Before fun setUp() {
        context = RuntimeEnvironment.getApplication()
        context.getSharedPreferences(LearningTrackStore.FILE, Context.MODE_PRIVATE).edit().clear().commit()
    }

    @Test fun `default is German C1 and both languages are offered`() {
        assertEquals(LearningTrackStore.DEFAULT, LearningTrackStore.load(context))
        val langs = LearningTrackStore.available().map { it.language.code }.toSet()
        assertEquals(setOf("de", "it"), langs)
    }

    @Test fun `saved track round trips`() {
        val it = LearningTrack(LanguageId("it"), CefrLevel.A1)
        assertTrue(LearningTrackStore.save(context, it))
        assertEquals(it, LearningTrackStore.load(context))
    }

    @Test fun `unavailable track is rejected and the old one kept`() {
        val bad = LearningTrack(LanguageId("fr"), CefrLevel.B2)
        assertFalse(LearningTrackStore.save(context, bad))
        assertEquals(LearningTrackStore.DEFAULT, LearningTrackStore.load(context))
    }

    @Test fun `garbage in prefs falls back to default`() {
        context.getSharedPreferences(LearningTrackStore.FILE, Context.MODE_PRIVATE).edit().putString("track_v1", "xx--").commit()
        assertEquals(LearningTrackStore.DEFAULT, LearningTrackStore.load(context))
    }
}
