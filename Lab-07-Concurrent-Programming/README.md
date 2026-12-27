# Lab 07 — Concurrent Programming

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Date:** November 23, 2026

## Objective
Design and implement concurrent programming mechanisms using Python `threading` and `multiprocessing`, and understand the Global Interpreter Lock (GIL).

## Tasks & Deliverables
- **Task 1 (`Code/task1_two_threads.py`):** Running two groups of threads printing `"hello A"` and `"hello B"`.
- **Task 2 (`Code/task2_named_threads.py`):** Named threads (`Reader`, `Writer`, `Logger`) coordinated with `threading.Event()`.
- **Task 3 (`Code/task3_thread_sleep.py`):** Two threads with different sleep intervals (`0.1s` vs `0.3s`) demonstrating scheduling frequency.
- **Task 4 (`Code/task4_processes.py`):** Two `multiprocessing.Process` instances printing numbers `1–10` and letters `A–Z`.
- **Task 5 (`Code/task5_thread_vs_process.py`):** Performance comparison of 2 threads vs 2 processes looping from `1` to `5,000,000`.
- **Task 6 / Self Study (`Code/task6_shared_counter.py`):** Inter-process shared counter using `multiprocessing.Value("i", 0)` and `count.get_lock()` reaching `200,000`.

## Contents
- `Lab-Manual.pdf` — Completed Lab 07 manual, explanations, code snippets, and outputs
- `Code/task1_two_threads.py` through `Code/task6_shared_counter.py`

## How to Run
```bash
python Code/task1_two_threads.py
python Code/task2_named_threads.py
python Code/task3_thread_sleep.py
python Code/task4_processes.py
python Code/task5_thread_vs_process.py
python Code/task6_shared_counter.py
```
