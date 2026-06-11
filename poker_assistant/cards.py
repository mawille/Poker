"""Kartenrepräsentation und Parsing.

Eine Karte ist ein Tupel (rank, suit):
  rank: 2..14  (11=J, 12=Q, 13=K, 14=A)
  suit: 0=Kreuz (c), 1=Karo (d), 2=Herz (h), 3=Pik (s)
"""

from __future__ import annotations

RANKS = "23456789TJQKA"
SUITS = "cdhs"
SUIT_SYMBOLS = {"c": "♣", "d": "♦", "h": "♥", "s": "♠"}

Card = tuple[int, int]


def parse_card(text: str) -> Card:
    """Parst z.B. 'As', 'Th', '9c' zu einer Karte."""
    text = text.strip()
    if len(text) != 2:
        raise ValueError(f"Ungültige Karte: {text!r} (Format: Rang+Farbe, z.B. 'As', 'Th', '9c')")
    rank_ch, suit_ch = text[0].upper(), text[1].lower()
    if rank_ch not in RANKS:
        raise ValueError(f"Ungültiger Rang: {rank_ch!r} (erlaubt: {RANKS})")
    if suit_ch not in SUITS:
        raise ValueError(f"Ungültige Farbe: {suit_ch!r} (erlaubt: {SUITS} = Kreuz/Karo/Herz/Pik)")
    return (RANKS.index(rank_ch) + 2, SUITS.index(suit_ch))


def parse_cards(text: str) -> list[Card]:
    """Parst mehrere Karten, getrennt durch Leerzeichen oder Kommas: 'As Kh' oder 'As,Kh'."""
    parts = text.replace(",", " ").split()
    return [parse_card(p) for p in parts]


def card_str(card: Card) -> str:
    """Karte als String, z.B. 'A♠'."""
    rank, suit = card
    return RANKS[rank - 2] + SUIT_SYMBOLS[SUITS[suit]]


def card_code(card: Card) -> str:
    """Karte als ASCII-Code, z.B. 'As' (für Dateinamen/Templates)."""
    rank, suit = card
    return RANKS[rank - 2] + SUITS[suit]


def full_deck() -> list[Card]:
    return [(r, s) for r in range(2, 15) for s in range(4)]


ALL_CARD_CODES = [card_code(c) for c in full_deck()]
