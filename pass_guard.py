"""PassGuard: Score a password and explain how to make it stronger."""


import string
from getpass import getpass
from pathlib import Path

COMMON_FILE = Path(__file__).with_name("common_passwords.txt")


def check_length(pw):
    """Return 0-3 points based on length."""
    if len(pw) >= 16:
        return 3
    if len(pw) >= 12:
        return 2
    if len(pw) >= 8:
        return 1
    return 0


def has_lower(pw):
    return any(c.islower() for c in pw)


def has_upper(pw):
    return any(c.isupper() for c in pw)


def has_digit(pw):
    return any(c.isdigit() for c in pw)


def has_symbol(pw):
    return any(c in string.punctuation or c.isspace() for c in pw)


RULES = [
    (has_lower, "Add at least one lowercase letter"),
    (has_upper, "Add at least one uppercase letter"),
    (has_digit, "Add at least one digit"),
    (has_symbol, "Add at least one symbol"),
]


def load_common():
    try:
        text = COMMON_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        print("Note: common password list not found, skipping that check.")
        return set()
    return {line.strip().lower() for line in text.splitlines() if line.strip()}


def evaluate(pw, common=frozenset()):
    """Return (score, rating, tips). The score is out of 7."""
    if pw.lower() in common:
        return 0, "Weak", ["This is a very common password. Choose a different one"]

    score = check_length(pw)
    tips = []
    if len(pw) < 12:
        tips.append("Use at least 12 characters (16 or more is better)")

    for rule, tip in RULES:
        if rule(pw):
            score += 1
        else:
            tips.append(tip)

    if pw and len(set(pw)) <= len(pw) // 2:
        score = max(score - 2, 0)
        tips.append("Avoid repeating the same characters")

    if len(pw) < 8 or score <= 3:
        rating = "Weak"
    elif len(pw) < 12 or score <= 5:
        rating = "Medium"
    else:
        rating = "Strong"
    return score, rating, tips


def main():
    pw = getpass("Enter a password to check (input is hidden): ")
    if not pw:
        print("No password entered.")
        return
    score, rating, tips = evaluate(pw, load_common())
    print(f"\nScore: {score}/7  Rating: {rating}")
    for tip in tips:
        print(f" - {tip}")


if __name__ == "__main__":
    main()
