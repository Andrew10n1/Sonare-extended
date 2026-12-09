package com.example.domain.language

/** Result of one answered exercise. */
data class AnswerResult(val correct: Boolean, val expected: String)

/**
 * Plain state for playing a unit's exercises in order. UI-free so it can be unit tested.
 * Wrong answers are re-queued once at the end (retrieval practice: S5 in docs/research/LEVEL-NEEDS.md).
 */
class UnitSession(exercises: List<UnitExercise>) {
  private val queue = ArrayDeque(exercises)
  private val requeued = mutableSetOf<UnitExercise>()
  var correctCount = 0; private set
  var answeredCount = 0; private set

  val current: UnitExercise? get() = queue.firstOrNull()
  val isFinished: Boolean get() = queue.isEmpty()

  fun answer(given: String): AnswerResult? {
    val ex = queue.removeFirstOrNull() ?: return null
    val ok = normalize(given) == normalize(ex.answer)
    answeredCount++
    if (ok) correctCount++ else if (requeued.add(ex)) queue.addLast(ex)
    return AnswerResult(ok, ex.answer)
  }

  private fun normalize(s: String) = s.trim().trimEnd('.', '!', '?').lowercase().replace(Regex("\\s+"), " ")
}
