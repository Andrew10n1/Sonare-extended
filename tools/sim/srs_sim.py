#!/usr/bin/env python3
"""Learner-model simulation: compare review-scheduling strategies per CEFR level.

IMPORTANT: this is a sanity check of scheduling logic under ASSUMED memory parameters
(see LEVEL_PARAMS). It is not evidence about real learners. Real evidence is in
docs/research/LEVEL-NEEDS.md. Replace the parameters with measured values from app logs
when real usage data exists.
"""
import math, random, statistics, json, sys

# Assumed per-level memory parameters (design assumption, flagged weak):
# s0: days until recall falls to 90% after first successful learning; k: stability growth on success;
# daily_budget: reviews a learner will do per day; new_per_day: new words introduced.
LEVEL_PARAMS = {
    "A1": dict(s0=1.0, k=1.6, noise=0.45, daily_budget=40, new_per_day=8),
    "A2": dict(s0=1.3, k=1.8, noise=0.40, daily_budget=50, new_per_day=10),
    "B1": dict(s0=1.7, k=2.0, noise=0.35, daily_budget=60, new_per_day=12),
    "B2": dict(s0=2.1, k=2.2, noise=0.30, daily_budget=60, new_per_day=12),
    "C1": dict(s0=2.6, k=2.4, noise=0.30, daily_budget=60, new_per_day=10),
}

def recall_p(S, t): return 0.9 ** (t / S)   # S = days until recall falls to 90%

class Card:
    def __init__(s, p, rng, born):
        s.S = p["s0"] * math.exp(rng.gauss(0, p["noise"]))
        s.last = born; s.due = born + 1; s.step = 0; s.reviews = 0

def schedule(strategy, card, p_recall_at_review, success):
    if strategy == "ladder":      # fixed ladder 1,3,7,14,30
        ladder = [1, 3, 7, 14, 30]
        card.step = min(card.step + 1, len(ladder) - 1) if success else 0
        return ladder[card.step]
    if strategy.startswith("expand"):   # expanding by multiplier
        mult = float(strategy[6:])
        card.step = card.step + 1 if success else 0
        return max(1, round(1 * mult ** card.step))
    if strategy.startswith("target"):   # schedule when estimated recall hits target
        tgt = float(strategy[6:])
        return max(1, round(card.S * math.log(tgt) / math.log(0.9)))
    raise ValueError(strategy)

def run(level, strategy, days=90, seed=1, learners=30):
    p = LEVEL_PARAMS[level]; out = []
    for li in range(learners):
        rng = random.Random(seed * 1000 + li)
        cards = []; reviews_total = 0
        for day in range(days):
            for _ in range(p["new_per_day"]):
                cards.append(Card(p, rng, day))
            due = [c for c in cards if c.due <= day]
            due.sort(key=lambda c: c.due)
            for c in due[: p["daily_budget"]]:
                t = day - c.last
                pr = recall_p(c.S, max(t, 0.01))
                ok = rng.random() < pr
                c.reviews += 1; reviews_total += 1
                if ok: c.S *= 1 + (p["k"] - 1) * (1 - pr) ** 0.5 + 0.15
                else: c.S = max(p["s0"] * 0.7, c.S * 0.4)
                c.last = day
                c.due = day + schedule(strategy, c, pr, ok)
        final = statistics.mean(recall_p(c.S, day + 1 - c.last) for c in cards)
        backlog = sum(1 for c in cards if c.due <= days)
        out.append((final, reviews_total / len(cards), backlog / len(cards)))
    m = [statistics.mean(x[i] for x in out) for i in range(3)]
    return dict(recall=round(m[0], 3), reviews_per_card=round(m[1], 2), overdue_share=round(m[2], 3))

if __name__ == "__main__":
    strategies = ["ladder", "expand2.0", "expand2.5", "target0.9", "target0.8", "target0.7"]
    res = {lv: {s: run(lv, s) for s in strategies} for lv in LEVEL_PARAMS}
    print(json.dumps(res, indent=1))
