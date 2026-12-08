package com.example.ui.screens

import android.content.Context
import com.example.domain.language.CefrLevel
import com.example.domain.language.LanguageId
import com.example.domain.language.LearningTrack
import com.example.domain.language.Languages

/**
 * The learner's current track (language + level). Own small SharedPreferences file, not in the
 * include-only backup rules. Content and progress will read this to pick their pack and level.
 * Default stays German C1 until Italian content ships (Sonare Extended, 8 Dec 2026).
 */
internal object LearningTrackStore {
    const val FILE = "sonare_learning_track"
    private const val KEY = "track_v1"
    val DEFAULT = LearningTrack(LanguageId("de"), CefrLevel.C1)

    /** Tracks offered by the registered language packs. */
    fun available(): List<LearningTrack> = Languages.registry.tracks()

    fun load(context: Context): LearningTrack = runCatching {
        val raw = context.applicationContext.getSharedPreferences(FILE, Context.MODE_PRIVATE).getString(KEY, null)
        LearningTrack.parse(raw ?: "")?.takeIf { it in available() } ?: DEFAULT
    }.getOrDefault(DEFAULT)

    /** Returns false (and stores nothing) when the track is not offered by any pack. */
    fun save(context: Context, track: LearningTrack): Boolean {
        if (track !in available()) return false
        return runCatching {
            context.applicationContext.getSharedPreferences(FILE, Context.MODE_PRIVATE)
                .edit().putString(KEY, track.key).commit()
        }.getOrDefault(false)
    }
}
