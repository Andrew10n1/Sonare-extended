package com.example.data.language

import com.example.domain.language.CefrLevel
import com.example.domain.language.ChoicePrompt
import com.example.domain.language.GrammarNote
import com.example.domain.language.LanguageId
import com.example.domain.language.LanguageUnit
import com.example.domain.language.LearningTrack
import com.example.domain.language.ReadingText
import com.example.domain.language.UnitExercise
import com.example.domain.language.VocabItem
import org.json.JSONArray
import org.json.JSONObject

/**
 * Parses a unit file (languages/<code>/content/<level>/unit-NN.json) into a [LanguageUnit].
 * Strict: a malformed unit returns null so one bad file never crashes loading. The vocab key is
 * the language code ("it") and "en" for the gloss, matching tools/content_lint.py.
 */
object LanguageUnitParser {
    fun parse(raw: String): LanguageUnit? = runCatching { parse(JSONObject(raw)) }.getOrNull()

    fun parse(o: JSONObject): LanguageUnit? {
        val lang = o.optString("language").takeIf { it.isNotBlank() } ?: return null
        val level = CefrLevel.fromCode(o.optString("level")) ?: return null
        val id = o.optString("id").takeIf { it.isNotBlank() } ?: return null
        val track = LearningTrack(LanguageId(lang), level)
        val vocab = o.optJSONArray("vocab").objects().mapNotNull { v ->
            val t = v.optString(lang); val g = v.optString("en")
            if (t.isBlank() || g.isBlank()) null else VocabItem(t, g)
        }
        val reading = o.optJSONObject("reading")?.let {
            val text = it.optString("text")
            if (text.isBlank()) null else ReadingText(it.optString("title"), text, it.optString("source"), it.optString("licence"))
        }
        val grammar = o.optJSONObject("grammarNote")?.let { g ->
            GrammarNote(g.optString("title"), g.optJSONArray("structuredInput").objects().mapNotNull(::choicePrompt))
        }
        val exercises = o.optJSONArray("exercises").objects().mapNotNull(::exercise)
        if (exercises.isEmpty()) return null
        val assets = o.optJSONArray("assets")?.let { a -> (0 until a.length()).map { a.getString(it) } } ?: emptyList()
        return LanguageUnit(id, track, o.optString("title"), o.optString("canDo"), vocab, reading, grammar, exercises, assets)
    }

    private fun JSONArray?.objects(): List<JSONObject> =
        if (this == null) emptyList() else (0 until length()).mapNotNull { optJSONObject(it) }

    private fun strings(a: JSONArray?): List<String> =
        if (a == null) emptyList() else (0 until a.length()).map { a.getString(it) }

    private fun choicePrompt(o: JSONObject): ChoicePrompt? {
        val options = strings(o.optJSONArray("options")); val answer = o.optString("answer")
        return if (options.size >= 2 && answer in options) ChoicePrompt(o.optString("prompt"), options, answer) else null
    }

    private fun exercise(o: JSONObject): UnitExercise? {
        val prompt = o.optString("prompt"); val answer = o.optString("answer")
        if (prompt.isBlank() || answer.isBlank()) return null
        return when (o.optString("type")) {
            "choice", "gap" -> {
                val options = strings(o.optJSONArray("options"))
                if (options.size < 2 || answer !in options) null
                else if (o.optString("type") == "gap") UnitExercise.Gap(prompt, options, answer)
                else UnitExercise.Choice(prompt, options, answer)
            }
            "order" -> UnitExercise.Order(prompt, answer)
            else -> null
        }
    }
}
