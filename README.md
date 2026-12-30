# CSE-301 — Software Construction and Development (SCD-Labs)

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student Name:** Muhammad Bilal
- **Student ID:** `24SP-010-SE`

This repository contains all completed lab manuals, documentation, and source code for **CSE-301 Software Construction and Development** organized according to the Lab 11 repository structure.

## Lab Index

| Lab | Topic | Date | Contents |
| --- | --- | --- | --- |
| [Lab 01](Lab-01-Requirement-Elicitation/) | Requirement Elicitation | Sep 27, 2026 | Requirements Gathering Template v1.0 (AI Accessibility Assistant) |
| [Lab 02](Lab-02-Project-Planning-and-Analysis/) | Project Planning & Analysis | Sep 29, 2026 | Progress Report, Team Charter, Risk Tracking Template |
| [Lab 03](Lab-03-Procedural-and-OOP/) | Procedural & OOP | — | Markdown parser state machine, AI Accessibility Assistant CLI (`aia.py`) |
| [Lab 04](Lab-04-Functional-Programming/) | Functional Programming | Oct 12, 2026 | Higher-order functions, `map`/`filter`/`reduce`, recursive `flatten_list` |
| [Lab 05](Lab-05-Code-Quality-and-Refactoring/) | Code Quality & Refactoring | Oct 26, 2026 | Static analysis reports (`flake8`, `pylint`, `mypy`, `bandit`) & refactored `aia_refactored.py` |
| [Lab 06](Lab-06-Exception-Handling-and-Fault-Tolerance/) | Exception Handling & Fault Tolerance | Nov 6, 2026 | Safe input reader, safe math library, resilient API fetch, 3-module checkpoint recovery |
| [Lab 07](Lab-07-Concurrent-Programming/) | Concurrent Programming | Nov 23, 2026 | Threading, named threads, sleep timing, multiprocessing, GIL benchmark, shared counter |
| [Lab 08](Lab-08-Abstract-Data-Types/) | Abstract Data Types | Nov 30, 2026 | Dense `Matrix`, `SparseMatrix` (COO/CSR), stack-based `UndoRedoManager` |
| [Lab 09](Lab-09-Test-Driven-Development/) | Test-Driven Development (TDD) | Dec 7, 2026 | Temperature converter, string utilities, `BankAccount`, `ShoppingCart` + unit tests |
| [Lab 10](Lab-10-GUI-Development-using-AI/) | GUI Development using AI | Dec 27, 2026 | UITU Student Portal (React 18 + Vite 6) with AI Academic Advisor Chatbot & screenshots |
| [Lab 11](Lab-11-Git-and-GitHub/) | Git and GitHub | — | Structured `SCD-Labs` repository setup & version control workflow |
| [Lab 12](Lab-12-Smart-University-Timetable-Generator/) | Smart University Timetable Generator | Dec 30, 2026 | Manual PDF, UI screenshots, modular Python + PySide6 app, design diagrams, `unittest` suite & AI Assistant |

## Repository Structure

```text
SCD-Labs/
├── README.md
├── .gitignore
├── Lab-01-Requirement-Elicitation/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-02-Project-Planning-and-Analysis/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-03-Procedural-and-OOP/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-04-Functional-Programming/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-05-Code-Quality-and-Refactoring/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-06-Exception-Handling-and-Fault-Tolerance/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-07-Concurrent-Programming/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-08-Abstract-Data-Types/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-09-Test-Driven-Development/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── Lab-10-GUI-Development-using-AI/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   ├── Lab_10_CSE-301_Muhammad_Bilal_24SP-010-SE.docx
│   ├── screenshots/
│   └── Code/
│       └── uitu-student-portal/
├── Lab-11-Git-and-GitHub/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
└── Lab-12-Smart-University-Timetable-Generator/
    ├── README.md
    ├── Lab-Manual.pdf
    ├── screenshots/
    └── Code/
        └── Smart-Timetable-Generator/
            ├── README.md
            ├── requirements.txt
            ├── assets/
            ├── data/
            ├── docs/
            ├── src/
            └── tests/
```

## Quick Start

### Python Labs (Labs 03–09)
Requires **Python 3.10+**:
```bash
# Run any lab script directly, e.g.:
python Lab-03-Procedural-and-OOP/Code/task1_markdown_parser.py
python Lab-08-Abstract-Data-Types/Code/task1_matrix.py

# Run Lab 09 unittest suite
python -m unittest discover -s Lab-09-Test-Driven-Development/Code -p "test_shopping_cart.py" -v
```

### Lab 10 — UITU Student Portal (React + Vite)
```bash
cd Lab-10-GUI-Development-using-AI/Code/uitu-student-portal
npm install
npm run dev
```

### Lab 12 — Smart University Timetable Generator (Python + PySide6)
```bash
cd Lab-12-Smart-University-Timetable-Generator/Code/Smart-Timetable-Generator
# Run unit tests (headless, no GUI needed)
python -m unittest discover -s tests -v

# Install dependencies and launch the desktop app
pip install -r requirements.txt
python src/main.py
```
