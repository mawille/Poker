"""7-Karten-Hand-Evaluator für Texas Hold'em.

evaluate7() bewertet die beste 5-Karten-Hand aus 7 Karten und gibt ein
vergleichbares Tupel zurück: größer = bessere Hand.

Kategorien:
  8 Straight Flush, 7 Vierling, 6 Full House, 5 Flush,
  4 Straße, 3 Drilling, 2 Zwei Paare, 1 Paar, 0 High Card
"""

from __future__ import annotations

from .cards import Card

HAND_NAMES = {
    8: "Straight Flush",
    7: "Vierling",
    6: "Full House",
    5: "Flush",
    4: "Straße",
    3: "Drilling",
    2: "Zwei Paare",
    1: "Ein Paar",
    0: "High Card",
}


def _straight_high(rank_set: set[int]) -> int:
    """Höchste Karte einer Straße in den Rängen, 0 wenn keine. Ass zählt auch als 1."""
    ranks = rank_set | ({1} if 14 in rank_set else set())
    best = 0
    for high in range(14, 4, -1):
        if all(r in ranks for r in range(high - 4, high + 1)):
            best = high
            break
    return best


def evaluate7(cards: list[Card]) -> tuple:
    """Bewertet 7 Karten (auch 5 oder 6 möglich). Rückgabe: vergleichbares Tupel."""
    ranks = [c[0] for c in cards]
    suits = [c[1] for c in cards]

    # Flush prüfen
    flush_suit = -1
    for s in range(4):
        if suits.count(s) >= 5:
            flush_suit = s
            break

    if flush_suit >= 0:
        flush_ranks = sorted((c[0] for c in cards if c[1] == flush_suit), reverse=True)
        sf_high = _straight_high(set(flush_ranks))
        if sf_high:
            return (8, sf_high)
        return (5, *flush_ranks[:5])

    counts: dict[int, int] = {}
    for r in ranks:
        counts[r] = counts.get(r, 0) + 1
    # Nach (Anzahl, Rang) absteigend sortieren
    by_count = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)

    if by_count[0][1] == 4:
        quad = by_count[0][0]
        kicker = max(r for r in ranks if r != quad)
        return (7, quad, kicker)

    if by_count[0][1] == 3 and len(by_count) > 1 and by_count[1][1] >= 2:
        return (6, by_count[0][0], by_count[1][0])

    straight = _straight_high(set(ranks))
    if straight:
        return (4, straight)

    if by_count[0][1] == 3:
        trips = by_count[0][0]
        kickers = sorted((r for r in ranks if r != trips), reverse=True)[:2]
        return (3, trips, *kickers)

    if by_count[0][1] == 2 and len(by_count) > 1 and by_count[1][1] == 2:
        hi, lo = by_count[0][0], by_count[1][0]
        kicker = max(r for r in ranks if r != hi and r != lo)
        return (2, hi, lo, kicker)

    if by_count[0][1] == 2:
        pair = by_count[0][0]
        kickers = sorted((r for r in ranks if r != pair), reverse=True)[:3]
        return (1, pair, *kickers)

    return (0, *sorted(ranks, reverse=True)[:5])


def hand_name(score: tuple) -> str:
    return HAND_NAMES[score[0]]
