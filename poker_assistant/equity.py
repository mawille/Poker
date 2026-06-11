"""Monte-Carlo-Equity-Berechnung: Gewinnwahrscheinlichkeit gegen N Gegner."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .cards import Card, full_deck
from .evaluator import evaluate7


@dataclass
class EquityResult:
    equity: float       # Anteil am Pot im Schnitt (Wins + anteilige Ties)
    win: float          # reine Gewinnwahrscheinlichkeit
    tie: float          # Wahrscheinlichkeit für Split
    iterations: int


def calculate_equity(
    hole: list[Card],
    board: list[Card],
    num_opponents: int = 1,
    iterations: int = 5000,
    rng: random.Random | None = None,
) -> EquityResult:
    """Simuliert zufällige Gegnerhände + Restboard und zählt Siege.

    hole: genau 2 eigene Karten
    board: 0, 3, 4 oder 5 Gemeinschaftskarten
    """
    if len(hole) != 2:
        raise ValueError("Es müssen genau 2 eigene Karten angegeben werden.")
    if len(board) not in (0, 3, 4, 5):
        raise ValueError("Board muss 0, 3, 4 oder 5 Karten haben.")
    if not 1 <= num_opponents <= 9:
        raise ValueError("Anzahl Gegner muss zwischen 1 und 9 liegen.")

    rng = rng or random.Random()
    known = set(hole) | set(board)
    if len(known) != len(hole) + len(board):
        raise ValueError("Doppelte Karten in Hand/Board.")
    deck = [c for c in full_deck() if c not in known]

    missing_board = 5 - len(board)
    needed = missing_board + 2 * num_opponents

    wins = ties = 0.0
    win_count = tie_count = 0
    for _ in range(iterations):
        drawn = rng.sample(deck, needed)
        sim_board = board + drawn[:missing_board]
        hero_score = evaluate7(hole + sim_board)

        best_opp = None
        num_best = 0
        idx = missing_board
        for _ in range(num_opponents):
            opp_score = evaluate7(drawn[idx:idx + 2] + sim_board)
            idx += 2
            if best_opp is None or opp_score > best_opp:
                best_opp, num_best = opp_score, 1
            elif opp_score == best_opp:
                num_best += 1

        if hero_score > best_opp:
            wins += 1.0
            win_count += 1
        elif hero_score == best_opp:
            ties += 1.0 / (num_best + 1)
            tie_count += 1

    return EquityResult(
        equity=(wins + ties) / iterations,
        win=win_count / iterations,
        tie=tie_count / iterations,
        iterations=iterations,
    )
