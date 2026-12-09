package com.example

import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.assertIsDisplayed
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.example.data.language.LanguageUnitRepository
import com.example.domain.language.CefrLevel
import com.example.domain.language.LanguageId
import com.example.domain.language.LearningTrack
import com.example.domain.language.UnitExercise
import com.example.ui.screens.LanguageUnitsScreen
import com.example.ui.screens.LearningTrackStore
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Emulator evidence for the Italian path: with the Italian A1 track selected, the units list shows the
 * shipped units, unit 1 opens, and all exercises can be answered correctly through the real UI.
 * Scope: the LanguageUnitsScreen only, not navigation from Profile.
 */
@RunWith(AndroidJUnit4::class)
class ItalianUnitsScreenTest {
    @get:Rule val rule = createComposeRule()

    @Test fun italianA1UnitOneCanBePlayedThrough() {
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        val track = LearningTrack(LanguageId("it"), CefrLevel.A1)
        assertTrue(LearningTrackStore.save(ctx, track))
        val units = LanguageUnitRepository.load(ctx, track)
        assertEquals(12, units.size)
        val unit = units.first()

        rule.setContent { LanguageUnitsScreen(onBack = {}) }
        rule.onNodeWithTag("unit_${unit.id}").assertIsDisplayed()
        rule.onNodeWithTag("unit_${unit.id}").performClick()
        rule.onNodeWithText("Practice").performScrollTo().performClick()

        for (ex in unit.exercises) {
            when (ex) {
                is UnitExercise.Order -> {
                    rule.onNodeWithText("Your answer").performScrollTo().performTextInput(ex.answer)
                    rule.onNodeWithText("Check").performScrollTo().performClick()
                }
                else -> rule.onAllNodesWithText(ex.answer).onFirst().performScrollTo().performClick()
            }
            rule.waitForIdle()
        }
        rule.onNodeWithTag("unit_done").assertIsDisplayed()
    }
}
