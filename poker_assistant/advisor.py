"""Empfehlungslogik: Fold / Check / Call / Raise basierend auf Equity und Pot Odds."""

from __future__ import annotations

from dataclasses import dataclass

from .cards import Card
from .equity import EquityResult, calculate_equity
from .evaluator import evaluate7, hand_name


@dataclass
class Advice:
    action: str          # "FOLD", "CHECK", "CALL", "RAISE"
    equity: EquityResult
    pot_odds: float      # benötigte Equity für einen profitablen Call (0 wenn nichts zu callen)
    reason: str
    hand: str | None     # aktuelle Handkategorie (ab Flop), z.B. "Zwei Paare"


# Equity-Puffer: erst wenn die Equity die Pot Odds deutlich übertrifft, raisen wir.
RAISE_MARGIN = 0.15
# Ohne Einsatz (Check möglich): ab dieser Equity setzen/raisen wir trotzdem (Value Bet).
VALUE_BET_THRESHOLD = 0.55


def get_advice(
    hole: list[Card],
    board: list[Card],
    pot: float,
    to_call: float,
    num_opponents: int = 1,
    iterations: int = 5000,
) -> Advice:
    """Berechnet Equity und leitet daraus eine Empfehlung ab.

    pot:     aktueller Pot (ohne den eigenen Call)
    to_call: Betrag, den du zahlen müsstest, um mitzugehen (0 = Check möglich)
    """
    eq = calculate_equity(hole, board, num_opponents, iterations)
    hand = hand_name(evaluate7(hole + board)) if len(board) >= 3 else None

    if to_call > 0:
        pot_odds = to_call / (pot + to_call)
    else:
        pot_odds = 0.0

    e = eq.equity
    pct = f"{e * 100:.0f}%"

    if to_call <= 0:
        # Check ist gratis möglich
        if e >= VALUE_BET_THRESHOLD:
            action = "RAISE"
            reason = (f"Equity {pct} gegen {num_opponents} Gegner – stark genug "
                      f"für eine Value Bet/Raise.")
        else:
            action = "CHECK"
            reason = f"Equity {pct} – Check ist gratis, kein Grund zu investieren."
    else:
        odds_pct = f"{pot_odds * 100:.0f}%"
        if e >= pot_odds + RAISE_MARGIN:
            action = "RAISE"
            reason = (f"Equity {pct} liegt deutlich über den benötigten Pot Odds "
                      f"({odds_pct}) – erhöhen für Value.")
        elif e >= pot_odds:
            action = "CALL"
            reason = (f"Equity {pct} ≥ Pot Odds {odds_pct} – Call ist langfristig "
                      f"profitabel.")
        else:
            action = "FOLD"
            reason = (f"Equity {pct} liegt unter den benötigten Pot Odds ({odds_pct}) – "
                      f"Call wäre langfristig Verlust.")

    return Advice(action=action, equity=eq, pot_odds=pot_odds, reason=reason, hand=hand)
