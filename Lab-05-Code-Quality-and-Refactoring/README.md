# Lab 05 — Code Quality, Refactoring, and Static Analysis

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Date:** October 26, 2026

## Objective
Understand the importance of code quality and refactoring and learn how static analysis tools (`flake8`, `pylint`, `mypy`, `bandit`) improve software reliability and maintainability.

## Tasks & Deliverables
- **Task 1:** Generated static analysis reports (`flake8`, `mypy`, `pylint`, `bandit`) against `aia.py` from Lab 03 (documented in `Lab-Manual.pdf`).
- **Task 2 (`Code/aia_refactored.py`):** Refactored `aia.py` with one-import-per-line formatting, dict literals for `THEMES`, type hints, docstrings, `cleanup_temp_files()`, narrowed exception clauses, f-string formatting in `ansi_preview()`, and pylint inline disables for third-party API compatibility (`setProperty`, `runAndWait`).
- **Task 3:** Ongoing commitment to statically analyze future lab code.

## Contents
- `Lab-Manual.pdf` — Completed Lab 05 manual, static analysis reports, and refactored code
- `Code/aia_refactored.py` — Refactored AI Accessibility Assistant CLI

## How to Run & Analyze
```bash
python Code/aia_refactored.py
# Optional static analysis:
pip install flake8 pylint mypy bandit
flake8 Code/aia_refactored.py
pylint Code/aia_refactored.py
mypy Code/aia_refactored.py
bandit Code/aia_refactored.py
```
