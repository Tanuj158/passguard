"""PassGuard: Score a password and explain how to make it stronger."""


import math
import re
import string
from getpass import getpass
from pathlib import Path

COMMON_FILE = Path(__file__).with_name("common.txt")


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


SEQUENCES = [
    "abcdefghijklmnopqrstuvwxyz",
    "01234567890",
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
]
GUESSES_PER_SECOND = 10_000_000_000


def estimate_entropy(pw):
    """Return length * log2(pool_size), in bits."""
    pool = 0
    if any(c in string.ascii_lowercase for c in pw):
        pool += 26
    if any(c in string.ascii_uppercase for c in pw):
        pool += 26
    if any(c in string.digits for c in pw):
        pool += 10
    if any(c in string.punctuation or c == " " for c in pw):
        pool += 33
    if any(not c.isascii() for c in pw):
        pool += 100
    return len(pw) * math.log2(pool) if pool else 0.0


def has_common_word(pw, common):
    lowered = pw.lower()
    return any(len(w) >= 4 and w.isalpha() and w in lowered for w in common)


def has_sequence(pw):
    """Find 4 neighbouring keys or characters, forwards or backwards."""
    lowered = pw.lower()
    return any(
        run[i:i + 4] in lowered
        for seq in SEQUENCES
        for run in (seq, seq[::-1])
        for i in range(len(run) - 3)
    )


def has_repeats(pw):
    return re.search(r"(.)\1\1", pw) is not None


def has_year(pw):
    return re.search(r"(19|20)\d\d", pw) is not None


def find_patterns(pw, common):
    """Return one tip for each weak pattern found."""
    checks = [
        (has_common_word(pw, common), "Remove common words such as 'password'"),
        (has_sequence(pw), "Avoid sequences such as 'qwerty' or '1234'"),
        (has_repeats(pw), "Avoid repeating a character 3 or more times"),
        (has_year(pw), "Avoid years such as '2004'"),
    ]
    return [tip for found, tip in checks if found]


def crack_time(bits):
    """Average time to brute-force, in plain English."""
    if bits > 100:
        return "billions of years or more"
    seconds = 2 ** bits / 2 / GUESSES_PER_SECOND
    if seconds < 1:
        return "less than a second"
    units = [("years", 31_536_000), ("days", 86_400), ("hours", 3600),
             ("minutes", 60), ("seconds", 1)]
    for name, size in units:
        if seconds >= size:
            return f"about {seconds / size:,.0f} {name}"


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

    patterns = find_patterns(pw, common)
    if pw and len(set(pw)) <= len(pw) // 2:
        patterns.append("Use a wider mix of different characters")
    tips.extend(patterns)
    score = max(score - 2 * len(patterns), 0)

    return score, rate(pw, score, patterns), tips


def rate(pw, score, patterns):
    if len(pw) < 8 or score <= 3:
        return "Weak"
    if patterns or len(pw) < 12 or score <= 5:
        return "Medium"
    return "Strong"


def main():
    pw = getpass("Enter a password to check (input is hidden): ")
    if not pw:
        print("No password entered.")
        return
    common = load_common()
    score, rating, tips = evaluate(pw, common)
    print(f"\nScore: {score}/7  Rating: {rating}")
    bits = estimate_entropy(pw)
    print(f"Estimated entropy: {bits:.1f} bits")
    if pw.lower() in common or find_patterns(pw, common):
        print("Crack time: much faster than entropy suggests (predictable)")
    else:
        print(f"Brute-force time at 10 billion guesses/s: {crack_time(bits)}")
    for tip in tips:
        print(f" - {tip}")


if __name__ == "__main__":
    main()
