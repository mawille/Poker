"""Kartenerkennung per Template-Matching (OpenCV).

Funktionsweise: Beim Kalibrieren speicherst du für jede Karte, die auf dem
Tisch erscheint, einen Schnappschuss als Template (z.B. 'As.png'). Im
Live-Betrieb wird jede Region mit allen Templates verglichen; der beste
Treffer über dem Schwellwert gilt als erkannte Karte.
"""

from __future__ import annotations

import cv2
import numpy as np

from .capture import TEMPLATE_DIR
from .cards import Card, parse_card

MATCH_THRESHOLD = 0.80
TEMPLATE_SIZE = (60, 84)  # (Breite, Höhe) – alle Templates werden normalisiert


def _normalize(img: np.ndarray) -> np.ndarray:
    return cv2.resize(img, TEMPLATE_SIZE, interpolation=cv2.INTER_AREA)


class CardRecognizer:
    def __init__(self) -> None:
        self.templates: dict[str, np.ndarray] = {}
        self.reload()

    def reload(self) -> None:
        """Lädt alle Templates aus dem Template-Verzeichnis."""
        self.templates.clear()
        if not TEMPLATE_DIR.exists():
            return
        for path in TEMPLATE_DIR.glob("*.png"):
            code = path.stem  # z.B. "As"
            try:
                parse_card(code)
            except ValueError:
                continue
            img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
            if img is not None:
                self.templates[code] = _normalize(img)

    @property
    def num_templates(self) -> int:
        return len(self.templates)

    def save_template(self, code: str, img: np.ndarray) -> None:
        """Speichert einen Regionen-Schnappschuss als Template für Karte `code`."""
        parse_card(code)  # validieren
        TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(TEMPLATE_DIR / f"{code}.png"), _normalize(img))
        self.reload()

    def recognize(self, img: np.ndarray) -> tuple[Card | None, float]:
        """Erkennt die Karte in einem Regionen-Bild.

        Rückgabe: (Karte, Score) oder (None, bester Score) wenn nichts passt
        (z.B. weil dort gerade keine Karte liegt).
        """
        if not self.templates:
            return None, 0.0
        target = _normalize(img)
        best_code, best_score = None, -1.0
        for code, tmpl in self.templates.items():
            score = cv2.matchTemplate(target, tmpl, cv2.TM_CCOEFF_NORMED)[0][0]
            if score > best_score:
                best_code, best_score = code, float(score)
        if best_score >= MATCH_THRESHOLD and best_code is not None:
            return parse_card(best_code), best_score
        return None, best_score
