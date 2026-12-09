package com.example.domain.language

/** Picks the FSRS target retention: the learner's own setting wins, else the level's default. */
object RetentionDefaults {
  const val MIN = 0.72f
  const val MAX = 0.97f

  fun effective(userPref: Float?, level: CefrLevel): Float =
    (userPref ?: LevelConfigs.forLevel(level).srsTargetRecall.toFloat()).coerceIn(MIN, MAX)
}
