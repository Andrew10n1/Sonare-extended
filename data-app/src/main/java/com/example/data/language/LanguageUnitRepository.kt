package com.example.data.language

import android.content.Context
import com.example.domain.language.LanguageUnit
import com.example.domain.language.LearningTrack

/** Reads the units of a track from the packaged language packs (assets/<code>/content/<level>/). */
object LanguageUnitRepository {
    fun load(context: Context, track: LearningTrack): List<LanguageUnit> = runCatching {
        val dir = "${track.language.code}/content/${track.level.code}"
        val names = context.assets.list(dir).orEmpty().filter { it.endsWith(".json") }.sorted()
        names.mapNotNull { n ->
            runCatching { context.assets.open("$dir/$n").bufferedReader().use { it.readText() } }.getOrNull()
                ?.let(LanguageUnitParser::parse)
        }
    }.getOrDefault(emptyList())
}
