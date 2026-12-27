# Lab 03 — Procedural and Object-Oriented Programming

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)

## Objective
Introduce imperative and procedural programming paradigms and implement object-oriented principles in Python using clean design, modularity, and code reusability.

## Tasks & Deliverables
- **Task 1 (`Code/task1_markdown_parser.py`):** Character-level state machine `parse_markdown_headers(text)` converting `#` and `##` markdown headers into ASCII underlined formatting without regex, `.split()`, or `.startswith()`.
- **Task 2 (`Code/aia.py`):** Terminal-based **AI Accessibility Assistant** implementing settings persistence, screen capture/image preprocessing/zoom, Tesseract OCR integration, Anthropic AI simplification/explanation/description, text-to-speech (`Speaker`), speech-to-text (`listen`), and the interactive CLI (`App`).

## Contents
- `Lab-Manual.pdf` — Completed Lab 03 manual, UML class diagram, code, and outputs
- `Code/task1_markdown_parser.py` — Markdown header parser state machine
- `Code/aia.py` — AI Accessibility Assistant CLI application

## How to Run
```bash
python Code/task1_markdown_parser.py
python Code/aia.py
```
Optional dependencies for `aia.py`:
```bash
pip install Pillow pytesseract requests colorama
# Optional voice/microphone support:
pip install pyttsx3 SpeechRecognition pyaudio
```
