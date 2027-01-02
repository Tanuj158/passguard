# PassGuard

A command-line tool that scores a password and suggests how to make it stronger.

## Legal and ethical note
Scanning or attacking systems you do not own, or do not have written permission to test, is illegal.
This project only runs on your own machine. Use sample passwords in demos, never real ones.

## Run
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    python pass_guard.py

The program needs no third-party packages.

## Test
    pip install pytest
    pytest -v

## Scoring (out of 7)
- Length: 8+ = 1, 12+ = 2, 16+ = 3
- 1 point each for lowercase, uppercase, digit and symbol
- 2 points off for each weak pattern: common word, sequence, repeats, year, low variety
- Any pattern means the rating cannot be Strong
- Common passwords are rated Weak immediately

Strong requires at least 12 characters and a score of 6 or more.

## Limitations
Entropy and crack time are estimates that assume random characters.
This is a learning tool. It does not detect every predictable pattern and does not check breach databases.
The password is never printed or saved.
