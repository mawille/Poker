"""Live-Overlay: kleines Always-on-top-Fenster mit Equity und Empfehlung.

Scannt den Bildschirm periodisch, erkennt die Karten und zeigt:
- erkannte Hand + Board
- Gewinnwahrscheinlichkeit (Equity)
- Empfehlung (FOLD / CHECK / CALL / RAISE)

Pot, Call-Betrag und Gegneranzahl gibst du im Fenster ein (Beträge per
OCR zuverlässig zu lesen ist seitenabhängig fehleranfällig – Handarbeit
ist hier robuster).
"""

from __future__ import annotations

import threading
import tkinter as tk

from .advisor import get_advice
from .capture import ScreenCapture, load_regions
from .cards import card_str
from .recognition import CardRecognizer

SCAN_INTERVAL_MS = 2000
ACTION_COLORS = {
    "RAISE": "#2e9e4f",
    "CALL": "#3a7bd5",
    "CHECK": "#888888",
    "FOLD": "#c0392b",
}


class OverlayApp:
    def __init__(self) -> None:
        self.regions = load_regions()
        if not self.regions:
            raise SystemExit(
                "Keine Regionen kalibriert. Erst ausführen:\n"
                "  python -m poker_assistant calibrate"
            )
        self.capture = ScreenCapture()
        self.recognizer = CardRecognizer()
        if self.recognizer.num_templates == 0:
            print("Warnung: Keine Karten-Templates vorhanden. Erst einlernen:")
            print("  python -m poker_assistant teach")

        self.root = tk.Tk()
        self.root.title("Poker-Assistent")
        self.root.attributes("-topmost", True)
        self.root.geometry("+20+20")
        self.root.configure(bg="#1e1e1e")
        self._build_ui()
        self._busy = False

    def _build_ui(self) -> None:
        def label(text, size=11, **kw):
            return tk.Label(self.root, text=text, bg="#1e1e1e", fg="white",
                            font=("Arial", size), **kw)

        self.cards_label = label("Warte auf Karten...", size=14)
        self.cards_label.pack(padx=12, pady=(10, 4))

        self.hand_label = label("", size=11)
        self.hand_label.pack()

        self.equity_label = label("Equity: –", size=16)
        self.equity_label.pack(pady=4)

        self.action_label = tk.Label(self.root, text="–", bg="#444444", fg="white",
                                     font=("Arial", 22, "bold"), width=10)
        self.action_label.pack(pady=6)

        self.reason_label = label("", size=10, wraplength=320, justify="left")
        self.reason_label.pack(padx=12, pady=(0, 8))

        form = tk.Frame(self.root, bg="#1e1e1e")
        form.pack(padx=12, pady=(0, 10))

        self.pot_var = tk.StringVar(value="100")
        self.call_var = tk.StringVar(value="0")
        self.opp_var = tk.StringVar(value="1")
        for col, (text, var) in enumerate([
            ("Pot", self.pot_var), ("Zu zahlen", self.call_var), ("Gegner", self.opp_var),
        ]):
            tk.Label(form, text=text, bg="#1e1e1e", fg="#aaaaaa",
                     font=("Arial", 9)).grid(row=0, column=col, padx=4)
            tk.Entry(form, textvariable=var, width=8, justify="center",
                     bg="#2d2d2d", fg="white", insertbackground="white",
                     ).grid(row=1, column=col, padx=4)

    def _scan_regions(self):
        hole, board = [], []
        for name in ("hole1", "hole2"):
            if name in self.regions:
                card, _ = self.recognizer.recognize(self.capture.grab(self.regions[name]))
                if card:
                    hole.append(card)
        for name in ("board1", "board2", "board3", "board4", "board5"):
            if name in self.regions:
                card, _ = self.recognizer.recognize(self.capture.grab(self.regions[name]))
                if card:
                    board.append(card)
        return hole, board

    def _tick(self) -> None:
        if not self._busy:
            self._busy = True
            threading.Thread(target=self._scan_and_advise, daemon=True).start()
        self.root.after(SCAN_INTERVAL_MS, self._tick)

    def _scan_and_advise(self) -> None:
        try:
            hole, board = self._scan_regions()
            if len(hole) != 2 or len({*hole, *board}) != len(hole) + len(board):
                self.root.after(0, self._show_waiting, hole, board)
                return
            if len(board) not in (0, 3, 4, 5):
                board = board[:3] if len(board) > 3 else []

            try:
                pot = float(self.pot_var.get().replace(",", "."))
                to_call = float(self.call_var.get().replace(",", "."))
                opponents = int(self.opp_var.get())
            except ValueError:
                pot, to_call, opponents = 100.0, 0.0, 1

            advice = get_advice(hole, board, pot, to_call, opponents, iterations=3000)
            self.root.after(0, self._show_advice, hole, board, advice)
        except Exception as e:  # GUI darf nicht sterben
            print(f"Scan-Fehler: {e}")
        finally:
            self._busy = False

    def _show_waiting(self, hole, board) -> None:
        txt = " ".join(card_str(c) for c in hole) or "–"
        self.cards_label.config(text=f"Hand: {txt}  (warte auf 2 Karten)")
        self.action_label.config(text="–", bg="#444444")
        self.equity_label.config(text="Equity: –")
        self.hand_label.config(text="")
        self.reason_label.config(text="")

    def _show_advice(self, hole, board, advice) -> None:
        hole_txt = " ".join(card_str(c) for c in hole)
        board_txt = " ".join(card_str(c) for c in board) or "Preflop"
        self.cards_label.config(text=f"Hand: {hole_txt}   Board: {board_txt}")
        self.hand_label.config(text=advice.hand or "")
        e = advice.equity
        self.equity_label.config(
            text=f"Equity: {e.equity * 100:.0f}%  (Win {e.win * 100:.0f}%)")
        self.action_label.config(text=advice.action,
                                 bg=ACTION_COLORS.get(advice.action, "#444444"))
        self.reason_label.config(text=advice.reason)

    def run(self) -> None:
        self._tick()
        self.root.mainloop()
        self.capture.close()


def main() -> None:
    OverlayApp().run()
