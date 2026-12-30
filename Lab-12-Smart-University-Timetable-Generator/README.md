# Lab 12 — Smart University Timetable Generator

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Date:** December 30, 2026
- **Lab Manual:** [`Lab-Manual.pdf`](Lab-Manual.pdf) (14 pages — design diagrams, live UI screenshots, AI workflow, code excerpts, and unit test verification)
- **Repository:** [https://github.com/BilalDev-Hub/SCD-Labs](https://github.com/BilalDev-Hub/SCD-Labs)

## Objective
To design and develop an editable university timetable application by translating software requirements into a working Python solution, applying software design, data management, testing, and AI-assisted development techniques.

## Overview
The **Smart University Timetable Generator** is a modular Python desktop application built with **PySide6** and **ReportLab** that automates weekly scheduling, prevents conflicts through a UI-independent validator, supports manual editing, persists schedules in JSON, exports CSV/PDF timetables, and includes a hybrid **AI Timetable Assistant**.

### Implemented Functional Requirements (`FR-01`–`FR-09`)
- **FR-01 Manage Courses:** Add, view, update, and remove course offerings (`course_code`, `title`, `credit_hours`, `weekly_sessions`, `instructor_id`, `section_id`, `requires_lab`).
- **FR-02 Manage Instructors:** Register instructors with ID, name, assigned courses, and available day/time slots (preloaded with 36 UIT University Computing Sciences faculty members).
- **FR-03 Manage Classrooms:** Manage rooms with room number, capacity, and room type (`lecture` or `lab`).
- **FR-04 Define Scheduling Slots:** Configure working days and discrete `HH:MM` time slots.
- **FR-05 Generate Timetable:** Automatic conflict-free generation using backtracking search with Most Constrained Variable ordering.
- **FR-06 View Timetable:** Interactive weekly grid filterable by All, Section, Instructor, or Classroom.
- **FR-07 Edit Timetable:** Double-click any slot to edit day/time, room, or instructor with immediate validation.
- **FR-08 Validate Timetable:** Enforces all 6 constraints (`C-01` Instructor, `C-02` Room, `C-03` Section, `C-04` Instructor Availability, `C-05` Room Capacity, `C-06` Room Type), including partial interval overlaps; invalid edits/saves/exports are blocked.
- **FR-09 Save and Export:** Save approved timetables as JSON and export readable CSV or landscape A4 PDF reports.

### AI-Based Enhancement & Validation
- **Hybrid AI Timetable Assistant (`src/ai_assistant.py`):**
  1. **External LLM API (Optional):** Google Gemini API or OpenAI-compatible API via UI or `GEMINI_API_KEY` / `OPENAI_API_KEY`.
  2. **Offline Smart Assistant (Default):** Works with no API key using structured NLP intent parsing and a gap-reduction optimizer.
- **AI Correctness Rule:** AI suggestions **never** silently overwrite the timetable. Every proposal is checked by `TimetableValidator.validate_entry(...)` against `C-01`–`C-06`; conflicts are flagged and cannot be applied, and valid edits require explicit user confirmation via `Scheduler.apply_edit(...)`.

## Software Design Deliverables
All design artifacts and diagrams are in [`Code/Smart-Timetable-Generator/docs/`](Code/Smart-Timetable-Generator/docs/):
- [`requirements.md`](Code/Smart-Timetable-Generator/docs/requirements.md) — Actors, functional requirements, assumptions, and constraints
- [`design.md`](Code/Smart-Timetable-Generator/docs/design.md) — Architecture, data design, algorithm, and AI workflow documentation

### Use Case Diagram
![Use Case Diagram](Code/Smart-Timetable-Generator/docs/usecase.png)

### Class Diagram
![Class Diagram](Code/Smart-Timetable-Generator/docs/class_diagram.png)

### Data ER Diagram
![Data ER Diagram](Code/Smart-Timetable-Generator/docs/data_er_diagram.png)

### Application Flowchart
![Application Flowchart](Code/Smart-Timetable-Generator/docs/flowchart.png)

## UI Screenshots

### Weekly Timetable View
![Weekly Timetable View](screenshots/01-weekly-timetable.png)

### Courses Management Tab
![Courses Management Tab](screenshots/02-courses.png)

### Instructors Management Tab
![Instructors Management Tab](screenshots/03-instructors.png)

### Classrooms Management Tab
![Classrooms Management Tab](screenshots/04-classrooms.png)

### Sections & Time Slots Tab
![Sections and Time Slots Tab](screenshots/05-sections-slots.png)

### Edit Scheduled Entry Dialog
![Edit Scheduled Entry Dialog](screenshots/06-edit-entry-dialog.png)

### AI Assistant — Valid Move Proposal
![AI Assistant Valid Move Proposal](screenshots/07-ai-assistant-valid.png)

### AI Assistant — Conflict Blocked by Validator
![AI Assistant Conflict Blocked](screenshots/08-ai-assistant-conflict.png)

## Contents
```text
Lab-12-Smart-University-Timetable-Generator/
├── README.md
├── Lab-Manual.pdf
├── screenshots/
│   ├── 01-weekly-timetable.png
│   ├── 02-courses.png
│   ├── 03-instructors.png
│   ├── 04-classrooms.png
│   ├── 05-sections-slots.png
│   ├── 06-edit-entry-dialog.png
│   ├── 07-ai-assistant-valid.png
│   └── 08-ai-assistant-conflict.png
└── Code/
    └── Smart-Timetable-Generator/
        ├── README.md
        ├── requirements.txt
        ├── .gitignore
        ├── assets/
        │   └── uit_logo.png
        ├── data/
        │   └── sample_data.json
        ├── docs/
        │   ├── requirements.md
        │   ├── design.md
        │   ├── usecase.mmd / usecase.png
        │   ├── class_diagram.mmd / class_diagram.png
        │   ├── data_er_diagram.mmd / data_er_diagram.png
        │   └── flowchart.mmd / flowchart.png
        ├── src/
        │   ├── __init__.py
        │   ├── main.py
        │   ├── ui_main.py
        │   ├── course.py
        │   ├── instructor.py
        │   ├── classroom.py
        │   ├── timetable.py
        │   ├── scheduler.py
        │   └── ai_assistant.py
        └── tests/
            ├── __init__.py
            ├── test_scheduler.py
            └── test_timetable.py
```

## How to Run

### Run Unit Tests
Core scheduling and validation logic is decoupled from PySide6 so tests run headlessly:
```bash
cd Code/Smart-Timetable-Generator
python -m unittest discover -s tests -v
```

### Run Desktop Application
```bash
cd Code/Smart-Timetable-Generator
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\main.py
```
