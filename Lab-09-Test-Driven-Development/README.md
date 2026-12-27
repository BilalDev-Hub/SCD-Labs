# Lab 09 — Test-Driven Development (TDD)

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Date:** December 7, 2026

## Objective
Study and apply Test-Driven Development (TDD) and automated unit testing in Python using `unittest` and `pytest`.

## Tasks & Deliverables
- **Task 1 (`temperature_converter.py` / `test_temperature_converter.py`):** Fahrenheit/Celsius converter (`cal`, `far`, plus `to_celsius`/`to_fahrenheit` aliases) with `TypeError` and `ValueError` validation and 8 pytest test suites covering edge cases, NaN/Inf, large/small values, zero, and decimals.
- **Task 2 (`string_utils.py` / `test_string_utils.py`):** String utility functions (`reverse_string`, `is_palindrome`, `count_vowels`) with parametrized pytest cases.
- **Task 3 (`bank_account.py` / `test_bank_account.py`):** `BankAccount` class enforcing positive deposits/withdrawals and overdraft protection, verified with pytest.
- **Task 4 (`shopping_cart.py` / `test_shopping_cart.py`):** `ShoppingCart` class supporting add/update/remove items, totals, item counts, and percentage discounts, verified with 19 `unittest.TestCase` tests.

## Contents
- `Lab-Manual.pdf` — Completed Lab 09 manual, test cases, production code, and outputs
- `Code/temperature_converter.py`, `Code/test_temperature_converter.py`
- `Code/string_utils.py`, `Code/test_string_utils.py`
- `Code/bank_account.py`, `Code/test_bank_account.py`
- `Code/shopping_cart.py`, `Code/test_shopping_cart.py`

## How to Run Tests
```bash
# Built-in unittest suite (19 tests)
python -m unittest discover -s Code -p "test_shopping_cart.py" -v

# Full pytest suites (requires: pip install pytest)
python -m pytest Code -v
```
