# Poker-Assistent

Ein Texas-Hold'em-Assistent, der deine Karten **vom Bildschirm liest**, deine
Gewinnwahrscheinlichkeit (Equity) per Monte-Carlo-Simulation berechnet und dir
in einem kleinen Overlay-Fenster eine Empfehlung gibt: **FOLD / CHECK / CALL / RAISE**.

> ⚠️ **Hinweis:** Die meisten Echtgeld-Pokerseiten verbieten Echtzeit-Hilfsprogramme
> in ihren AGB – Nutzung dort kann zur Kontosperrung führen. Gedacht ist das Tool
> für Spielgeld, Home Games und zum Lernen.

## Installation

Benötigt Python 3.10+.

```bash
pip install -r requirements.txt
```

## Schnellstart (ohne Bildschirmerkennung)

Zum Ausprobieren kannst du Karten einfach eintippen:

```bash
python -m poker_assistant manual
```

Kartenformat: Rang (`2`–`9`, `T`, `J`, `Q`, `K`, `A`) + Farbe
(`c`=Kreuz, `d`=Karo, `h`=Herz, `s`=Pik), z.B. `As Kh` = Pik-Ass + Herz-König.

## Bildschirmerkennung einrichten

Die Erkennung funktioniert mit **Template-Matching**: Du legst einmal fest, *wo*
auf dem Bildschirm deine Karten liegen, und lernst dann jede Karte einmal ein.
Das ist unabhängig von der Pokerseite und sehr zuverlässig, solange Fenstergröße
und -position gleich bleiben.

**1. Regionen kalibrieren** – für jede Kartenposition (2 Handkarten, 5 Board-Karten)
ein Rechteck über die Karte ziehen:

```bash
python -m poker_assistant calibrate
```

**2. Karten einlernen** – während du spielst, scannt das Tool die Regionen und
fragt bei unbekannten Karten einmalig nach dem Code (z.B. `As`). Nach ein paar
Runden sind alle 52 Karten eingelernt:

```bash
python -m poker_assistant teach
```

**3. Live-Overlay starten:**

```bash
python -m poker_assistant run
```

Das Overlay bleibt immer im Vordergrund und aktualisiert sich alle 2 Sekunden.
Pot-Größe, zu zahlenden Betrag und Gegneranzahl gibst du im Fenster ein
(Beträge per OCR zu lesen ist seitenabhängig zu fehleranfällig).

Konfiguration und Templates liegen in `~/.poker_assistant/`. Wenn du Fenstergröße
oder Auflösung änderst, einfach neu kalibrieren.

## Wie die Empfehlung entsteht

1. **Equity:** Monte-Carlo-Simulation (5000+ Runden) – zufällige Gegnerhände und
   Restboard werden ausgeteilt und ausgewertet.
2. **Pot Odds:** benötigte Equity = `Call / (Pot + Call)`.
3. **Empfehlung:**
   - Equity deutlich über Pot Odds (+15 %) → **RAISE**
   - Equity ≥ Pot Odds → **CALL**
   - sonst → **FOLD** (bzw. **CHECK**, wenn nichts zu zahlen ist)
   - ohne Einsatz ab 55 % Equity → Value Bet (**RAISE**)

Das ist bewusst einfache, solide Pot-Odds-Strategie – Position, Ranges und
Spielertypen fließen (noch) nicht ein.

## Tests

```bash
pip install pytest
python -m pytest tests/
```
