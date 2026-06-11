"""Einstiegspunkt: python -m poker_assistant <befehl>"""

from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="poker_assistant",
        description="Poker-Assistent: liest Karten vom Bildschirm und empfiehlt Aktionen.",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("run", help="Live-Overlay starten (Standard)")
    sub.add_parser("calibrate", help="Kartenregionen auf dem Bildschirm festlegen")
    sub.add_parser("teach", help="Karten-Templates einlernen")
    sub.add_parser("manual", help="Karten manuell eingeben (ohne Bildschirmerkennung)")
    args = parser.parse_args()

    cmd = args.command or "run"
    if cmd == "calibrate":
        from .calibration import calibrate_regions
        calibrate_regions()
    elif cmd == "teach":
        from .calibration import teach_templates
        teach_templates()
    elif cmd == "manual":
        from .manual import main as manual_main
        manual_main()
    else:
        from .overlay import main as overlay_main
        overlay_main()


if __name__ == "__main__":
    main()
