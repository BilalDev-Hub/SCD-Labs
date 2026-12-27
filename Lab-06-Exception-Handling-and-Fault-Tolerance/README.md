# Lab 06 — Exception Handling and Fault Tolerance

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Date:** November 6, 2026

## Objective
Construct fault-tolerant programs by implementing Python exception-handling techniques (`try`, `except`, `else`, `finally`, custom exceptions, retries, and checkpoint recovery).

## Tasks & Deliverables
- **Task 1 (`Code/task1.py`):** `safe_read_int()` with custom `NegativeNumberError`, rejecting strings/decimals/negatives with up to 3 retry attempts.
- **Task 2 (`Code/task2.py`):** Safe math library (14+ operations) handling division by zero, overflow/underflow, type errors, and invalid operations via a `@_safe` decorator.
- **Task 3 (`Code/task3.py`):** Fault-tolerant `safe_fetch(url)` querying `https://official-joke-api.appspot.com/jokes/random` with retries and fallback dictionary on `Timeout`, `ConnectionError`, `HTTPError`, and `JSONDecodeError`.
- **Task 4 (`Code/task4/`):** Three-module fault-tolerant student record processor (`main.py`, `primary.py`, `recovery.py`) processing 20 records with simulated failures and atomic JSON checkpoint/backup recovery.

## Contents
- `Lab-Manual.pdf` — Completed Lab 06 manual, code snippets, and outputs
- `Code/task1.py`
- `Code/task2.py`
- `Code/task3.py`
- `Code/task4/main.py`, `Code/task4/primary.py`, `Code/task4/recovery.py`

## How to Run
```bash
python Code/task1.py
python Code/task2.py
python Code/task3.py      # requires: pip install requests
python Code/task4/main.py
```
