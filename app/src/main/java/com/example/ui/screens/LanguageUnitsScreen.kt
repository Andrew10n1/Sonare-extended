package com.example.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import com.example.data.language.LanguageUnitRepository
import com.example.domain.language.AnswerResult
import com.example.domain.language.LanguageUnit
import com.example.domain.language.UnitExercise
import com.example.domain.language.UnitSession

/** Sonare Extended: plays the units of the selected language and level (Italian A1 first). */
@Composable
fun LanguageUnitsScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val track = remember { LearningTrackStore.load(context) }
    val units = remember { LanguageUnitRepository.load(context, track) }
    var open by remember { mutableStateOf<LanguageUnit?>(null) }

    Column(
        Modifier.fillMaxSize().padding(16.dp).verticalScroll(rememberScrollState()).testTag("language_units_screen"),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        TextButton(onClick = { if (open != null) open = null else onBack() }) { Text("Back") }
        val u = open
        if (u == null) {
            Text("Units ${track.key.uppercase()}", style = MaterialTheme.typography.headlineSmall)
            if (units.isEmpty()) Text("No units for this track yet.")
            units.forEach { unit ->
                Text(
                    "${unit.title}\n${unit.canDo}",
                    Modifier.fillMaxWidth().clickable { open = unit }.padding(vertical = 8.dp).testTag("unit_${unit.id}")
                )
                HorizontalDivider()
            }
        } else UnitView(u)
    }
}

@Composable
private fun UnitView(unit: LanguageUnit) {
    var stage by remember(unit.id) { mutableStateOf(0) } // 0 words, 1 reading, 2 exercises
    Text(unit.title, style = MaterialTheme.typography.headlineSmall)
    Text(unit.canDo, style = MaterialTheme.typography.bodyMedium)
    Row3(stage) { stage = it }
    when (stage) {
        0 -> unit.vocab.forEach { Text("${it.target}  -  ${it.gloss}") }
        1 -> {
            unit.reading?.let { r ->
                Text(r.title, style = MaterialTheme.typography.titleMedium)
                Text(r.text)
                Text("Source: ${r.source} (${r.licence})", style = MaterialTheme.typography.labelSmall)
            }
            unit.grammarNote?.let { g ->
                Text(g.title, style = MaterialTheme.typography.titleSmall)
                g.structuredInput.forEach { p -> Text(p.prompt + "  [" + p.options.joinToString(" / ") + "]") }
            }
        }
        else -> ExercisePlayer(unit)
    }
}

@Composable
private fun Row3(stage: Int, onStage: (Int) -> Unit) {
    androidx.compose.foundation.layout.Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        listOf("Words", "Reading", "Practice").forEachIndexed { i, label ->
            TextButton(onClick = { onStage(i) }) { Text(if (i == stage) "[$label]" else label) }
        }
    }
}

@Composable
private fun ExercisePlayer(unit: LanguageUnit) {
    val session = remember(unit.id) { UnitSession(unit.exercises) }
    var tick by remember(unit.id) { mutableStateOf(0) }
    var last by remember(unit.id) { mutableStateOf<AnswerResult?>(null) }
    var typed by remember(unit.id) { mutableStateOf("") }
    tick.let { }
    val ex = session.current
    if (ex == null) {
        Text("Done: ${session.correctCount} correct of ${session.answeredCount} answers.", modifier = Modifier.testTag("unit_done"))
        return
    }
    Text(ex.prompt, style = MaterialTheme.typography.titleMedium)
    val options = when (ex) {
        is UnitExercise.Choice -> ex.options
        is UnitExercise.Gap -> ex.options
        is UnitExercise.Order -> emptyList()
    }
    options.forEach { o ->
        TextButton(onClick = { last = session.answer(o); tick++ }) { Text(o) }
    }
    if (ex is UnitExercise.Order) {
        androidx.compose.material3.OutlinedTextField(value = typed, onValueChange = { typed = it }, label = { Text("Your answer") })
        TextButton(onClick = { last = session.answer(typed); typed = ""; tick++ }) { Text("Check") }
    }
    last?.let { Text(if (it.correct) "Correct" else "Not quite. Answer: ${it.expected}") }
}
