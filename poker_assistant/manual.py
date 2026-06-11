"""Manueller Modus: Karten per Tastatur eingeben (kein Bildschirm nötig).

Praktisch zum Testen, Lernen oder wenn die Erkennung mal nicht greift.
"""

from __future__ import annotations

from .advisor import get_advice
from .cards import card_str, parse_cards


def _ask_float(prompt: str, default: float) -> float:
    raw = input(f"{prompt} [{default}]: ").strip().replace(",", ".")
    return float(raw) if raw else default


def _ask_int(prompt: str, default: int) -> int:
    raw = input(f"{prompt} [{default}]: ").strip()
    return int(raw) if raw else default


def main() -> None:
    print("Poker-Assistent – manueller Modus")
    print("Kartenformat: Rang (2-9, T, J, Q, K, A) + Farbe (c=Kreuz d=Karo h=Herz s=Pik)")
    print("Beispiel: 'As Kh' = Pik-Ass und Herz-König. 'q' = beenden.\n")

    while True:
        raw = input("Deine 2 Handkarten: ").strip()
        if raw.lower() == "q":
            break
        try:
            hole = parse_cards(raw)
            if len(hole) != 2:
                print("Bitte genau 2 Karten eingeben.\n")
                continue
            raw_board = input("Board (leer = Preflop): ").strip()
            board = parse_cards(raw_board) if raw_board else []
            pot = _ask_float("Pot", 100)
            to_call = _ask_float("Zu zahlender Betrag (0 = Check möglich)", 0)
            opponents = _ask_int("Anzahl Gegner", 1)

            advice = get_advice(hole, board, pot, to_call, opponents, iterations=10000)
            e = advice.equity
            print(f"\n  Hand:  {' '.join(card_str(c) for c in hole)}"
                  f"   Board: {' '.join(card_str(c) for c in board) or 'Preflop'}")
            if advice.hand:
                print(f"  Aktuell: {advice.hand}")
            print(f"  Equity: {e.equity * 100:.1f}%  "
                  f"(Win {e.win * 100:.1f}%, Split {e.tie * 100:.1f}%)")
            if advice.pot_odds:
                print(f"  Benötigte Equity (Pot Odds): {advice.pot_odds * 100:.1f}%")
            print(f"\n  >>> {advice.action} <<<")
            print(f"  {advice.reason}\n")
        except ValueError as e:
            print(f"Fehler: {e}\n")
