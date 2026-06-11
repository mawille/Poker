"""Kalibrierung: Bildschirmregionen festlegen und Karten-Templates einlernen.

Zwei Schritte:
1. Regionen festlegen: Für jede Kartenposition (2 Handkarten, 5 Board-Karten)
   ziehst du mit der Maus ein Rechteck über die Karte auf dem Pokertisch.
2. Templates einlernen: Während du spielst, liest das Tool die Regionen aus
   und du benennst unbekannte Karten einmalig (z.B. 'As') – danach werden
   sie automatisch erkannt.
"""

from __future__ import annotations

import tkinter as tk

from .capture import (REGION_LABELS, REGION_NAMES, Region, ScreenCapture,
                      load_regions, save_regions)
from .recognition import CardRecognizer


def _select_region(label: str) -> Region | None:
    """Vollbild-Overlay: Nutzer zieht ein Rechteck, Rückgabe als Region."""
    root = tk.Tk()
    root.attributes("-fullscreen", True)
    root.attributes("-alpha", 0.3)
    root.configure(bg="black")
    root.attributes("-topmost", True)

    canvas = tk.Canvas(root, cursor="cross", bg="grey11", highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_text(
        root.winfo_screenwidth() // 2, 60,
        text=f"Rechteck über »{label}« ziehen (Esc = abbrechen)",
        fill="white", font=("Arial", 22, "bold"),
    )

    result: dict[str, Region | None] = {"region": None}
    state = {"x0": 0, "y0": 0, "rect": None}

    def on_press(ev):
        state["x0"], state["y0"] = ev.x, ev.y
        state["rect"] = canvas.create_rectangle(ev.x, ev.y, ev.x, ev.y,
                                                outline="red", width=3)

    def on_drag(ev):
        canvas.coords(state["rect"], state["x0"], state["y0"], ev.x, ev.y)

    def on_release(ev):
        x0, y0 = state["x0"], state["y0"]
        left, top = min(x0, ev.x), min(y0, ev.y)
        w, h = abs(ev.x - x0), abs(ev.y - y0)
        if w > 5 and h > 5:
            result["region"] = Region(left=left, top=top, width=w, height=h)
        root.destroy()

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)
    root.bind("<Escape>", lambda ev: root.destroy())
    root.mainloop()
    return result["region"]


def calibrate_regions() -> None:
    """Fragt nacheinander alle 7 Kartenregionen ab und speichert sie."""
    print("Öffne dein Poker-Fenster, sodass alle Kartenpositionen sichtbar sind.")
    print("Tipp: Am besten in einem Moment kalibrieren, in dem alle 5 Board-Karten")
    print("liegen (oder die Positionen bekannt sind).\n")
    input("Enter drücken, um zu starten...")

    regions = load_regions()
    for name in REGION_NAMES:
        label = REGION_LABELS[name]
        region = _select_region(label)
        if region is None:
            print(f"Übersprungen: {label}")
            continue
        regions[name] = region
        print(f"OK: {label} -> {region}")

    save_regions(regions)
    print(f"\nGespeichert: {len(regions)} Regionen.")


def teach_templates() -> None:
    """Interaktives Einlernen: zeigt unbekannte Regionen und fragt nach dem Kartencode."""
    regions = load_regions()
    if not regions:
        print("Keine Regionen kalibriert. Erst 'calibrate' ausführen.")
        return

    cap = ScreenCapture()
    rec = CardRecognizer()
    print(f"{rec.num_templates} Templates geladen. 52 werden insgesamt gebraucht")
    print("(eine pro Karte – sie sammeln sich beim Spielen schnell an).\n")
    print("Befehle:  Enter = Regionen neu scannen,  q = beenden")
    print("Bei unbekannter Karte: Code eingeben (z.B. As, Th, 9c) oder leer = überspringen.\n")

    try:
        while True:
            cmd = input("Scannen? [Enter/q] ").strip().lower()
            if cmd == "q":
                break
            for name, region in regions.items():
                img = cap.grab(region)
                card, score = rec.recognize(img)
                if card is not None:
                    from .cards import card_str
                    print(f"  {REGION_LABELS[name]}: erkannt als {card_str(card)} "
                          f"(Score {score:.2f})")
                    continue
                code = input(f"  {REGION_LABELS[name]}: unbekannt (Score {score:.2f}). "
                             f"Welche Karte liegt dort? [Code/leer] ").strip()
                if code:
                    try:
                        rec.save_template(code, img)
                        print(f"    Template '{code}' gespeichert.")
                    except ValueError as e:
                        print(f"    Fehler: {e}")
    finally:
        cap.close()
    print(f"Fertig. {rec.num_templates} Templates vorhanden.")
