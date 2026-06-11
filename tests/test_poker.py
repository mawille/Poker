"""Tests für Evaluator, Equity und Advisor."""

import random

from poker_assistant.advisor import get_advice
from poker_assistant.cards import parse_cards
from poker_assistant.equity import calculate_equity
from poker_assistant.evaluator import evaluate7


def ev(text: str):
    return evaluate7(parse_cards(text))


def test_hand_categories():
    assert ev("As Ks Qs Js Ts 2c 3d")[0] == 8  # Royal/Straight Flush
    assert ev("Ah 2h 3h 4h 5h 9c 9d") == (8, 5)  # Wheel Straight Flush
    assert ev("9c 9d 9h 9s Ks 2c 3d")[0] == 7  # Vierling
    assert ev("9c 9d 9h Ks Kd 2c 3d")[0] == 6  # Full House
    assert ev("2s 5s 9s Js Ks 9c 9d")[0] == 5  # Flush schlägt Drilling
    assert ev("4c 5d 6h 7s 8c Ac Kd") == (4, 8)  # Straße
    assert ev("Ac 2d 3h 4s 5c Kd 9h") == (4, 5)  # Wheel
    assert ev("9c 9d 9h Ks Qd 2c 3d")[0] == 3  # Drilling
    assert ev("9c 9d Kh Ks Qd 2c 3d")[0] == 2  # Zwei Paare
    assert ev("9c 9d Kh Js Qd 2c 3d")[0] == 1  # Paar
    assert ev("9c 8d Kh Js Qd 2c 3d")[0] == 0  # High Card


def test_comparisons():
    # Höheres Paar gewinnt
    assert ev("Ac Ad Kh Js 9d 2c 3d") > ev("Kc Kd Ah Js 9d 2c 3d")
    # Kicker entscheidet
    assert ev("Ac Ad Kh Js 9d 2c 3d") > ev("Ah As Qh Js 9c 2d 3h")
    # Full House: Drilling zählt zuerst
    assert ev("9c 9d 9h 2s 2d Ac Kd") > ev("8c 8d 8h As Ad Kc Qd")


def test_equity_sanity():
    rng = random.Random(42)
    # AA preflop gegen 1 Gegner: ~85%
    aa = calculate_equity(parse_cards("As Ah"), [], 1, 4000, rng)
    assert 0.80 < aa.equity < 0.90
    # 72o preflop gegen 1 Gegner: ~35%
    trash = calculate_equity(parse_cards("7c 2d"), [], 1, 4000, rng)
    assert 0.28 < trash.equity < 0.42
    # Flopped Nuts (Royal Flush) = praktisch 100%
    nuts = calculate_equity(parse_cards("As Ks"), parse_cards("Qs Js Ts"), 2, 1000, rng)
    assert nuts.equity > 0.97


def test_advice():
    # Monster-Hand, Gegner setzt: RAISE
    a = get_advice(parse_cards("As Ks"), parse_cards("Qs Js Ts"), 100, 50, 1, 2000)
    assert a.action == "RAISE"
    # Müll-Hand, hoher Einsatz: FOLD
    a = get_advice(parse_cards("7c 2d"), parse_cards("As Kh Qd"), 100, 200, 2, 2000)
    assert a.action == "FOLD"
    # Müll-Hand, Check möglich: CHECK
    a = get_advice(parse_cards("7c 2d"), parse_cards("As Kh Qd"), 100, 0, 2, 2000)
    assert a.action == "CHECK"
