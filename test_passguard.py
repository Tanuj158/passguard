import pytest

from pass_guard import crack_time, estimate_entropy, evaluate, load_common

COMMON = load_common()


@pytest.mark.parametrize("pw, rating", [
    ("abc123", "Weak"),
    ("qwerty", "Weak"),
    ("Summer2026!", "Weak"),
    ("Password2024!", "Weak"),
    ("Mango7!Kite", "Medium"),
    ("Blue-Tiger7-Rides_Far", "Strong"),
])
def test_ratings(pw, rating):
    assert evaluate(pw, COMMON)[1] == rating


def test_password2024_flags_word_and_year():
    tips = " ".join(evaluate("Password2024!", COMMON)[2])
    assert "common words" in tips
    assert "years" in tips


@pytest.mark.parametrize("pw, word", [
    ("Zx!qwerty-Lmp9", "sequences"),
    ("Zx!4321-LmpQr", "sequences"),
    ("Blue-Tiger!!!Far7", "repeating"),
])
def test_patterns(pw, word):
    _, rating, tips = evaluate(pw, COMMON)
    assert rating != "Strong"
    assert word in " ".join(tips)


def test_entropy():
    assert estimate_entropy("") == 0
    assert estimate_entropy("abcd") == pytest.approx(18.8, abs=0.01)


def test_crack_time():
    assert crack_time(10) == "less than a second"
    assert "years" in crack_time(80)
