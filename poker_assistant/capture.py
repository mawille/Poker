"""Bildschirmaufnahme und Regionen-Konfiguration.

Die Konfiguration (wo auf dem Bildschirm die Karten liegen) wird in
~/.poker_assistant/config.json gespeichert, Karten-Templates in
~/.poker_assistant/templates/.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

import mss
import numpy as np

CONFIG_DIR = Path.home() / ".poker_assistant"
CONFIG_FILE = CONFIG_DIR / "config.json"
TEMPLATE_DIR = CONFIG_DIR / "templates"

# Namen der Regionen, die kalibriert werden müssen
REGION_NAMES = ["hole1", "hole2", "board1", "board2", "board3", "board4", "board5"]
REGION_LABELS = {
    "hole1": "Deine 1. Handkarte",
    "hole2": "Deine 2. Handkarte",
    "board1": "Board-Karte 1 (Flop)",
    "board2": "Board-Karte 2 (Flop)",
    "board3": "Board-Karte 3 (Flop)",
    "board4": "Board-Karte 4 (Turn)",
    "board5": "Board-Karte 5 (River)",
}


@dataclass
class Region:
    left: int
    top: int
    width: int
    height: int


def load_regions() -> dict[str, Region]:
    if not CONFIG_FILE.exists():
        return {}
    data = json.loads(CONFIG_FILE.read_text())
    return {name: Region(**r) for name, r in data.get("regions", {}).items()}


def save_regions(regions: dict[str, Region]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(
        {"regions": {name: asdict(r) for name, r in regions.items()}}, indent=2,
    ))


class ScreenCapture:
    """Nimmt einzelne Regionen des Bildschirms als Graustufen-Arrays auf."""

    def __init__(self) -> None:
        self._sct = mss.mss()

    def grab(self, region: Region) -> np.ndarray:
        shot = self._sct.grab({
            "left": region.left, "top": region.top,
            "width": region.width, "height": region.height,
        })
        img = np.asarray(shot)[:, :, :3]  # BGRA -> BGR
        # Graustufen für robustes Template-Matching
        gray = (0.114 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.299 * img[:, :, 2])
        return gray.astype(np.uint8)

    def close(self) -> None:
        self._sct.close()
