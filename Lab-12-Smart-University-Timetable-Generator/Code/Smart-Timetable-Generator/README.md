# Smart University Timetable Generator

**Course:** CSE-301 Software Construction and Development (Fall 2026)  
**University:** UIT University — Department of Computer Science  
**Lab:** Lab #12 (Full Python Backend + PySide6 Desktop Frontend + Standalone `.exe`)

---

## Overview

The **Smart University Timetable Generator** is a modular Python desktop application built with **PySide6** that automates weekly university scheduling, prevents scheduling conflicts through a UI-independent validator, supports manual editing, persists schedules in JSON, exports readable CSV and PDF timetables, and integrates a hybrid **AI Timetable Assistant**.

### Implemented Requirements (Lab #12)

- **FR-01 Manage Courses:** Add, view, update, and remove course offerings (`course_code`, `title`, `credit_hours`, `weekly_sessions`, `instructor_id`, `section_id`, `requires_lab`).
- **FR-02 Manage Instructors:** Add, view, update, and remove instructors (`instructor_id`, `name`, `assigned_courses`, `available_slots`). Preloaded with all **36 faculty members** from [UIT University Computing Sciences](https://uitu.edu.pk/faculty-members-computing-sciences/).
- **FR-03 Manage Classrooms:** Add, view, update, and remove classrooms (`room_number`, `capacity`, `room_type`: `lecture` or `lab`).
- **FR-04 Define Scheduling Slots:** Configure working days (default Monday–Friday, extensible) and discrete time slots (`HH:MM` 24-hour intervals).
- **FR-05 Generate Timetable:** Automatic conflict-free schedule generation using backtracking search with Most Constrained Variable ordering.
- **FR-06 View Timetable:** Interactive weekly grid (Time Interval × Working Days) with filters by All, Section, Instructor, or Classroom.
- **FR-07 Edit Timetable:** Double-click any cell (or use **Edit Selected Entry**) to change its day/time, room, or instructor with immediate constraint validation.
- **FR-08 Validate Timetable:** Enforces all 6 constraints (C-01 Instructor, C-02 Room, C-03 Section, C-04 Instructor Availability, C-05 Room Capacity, C-06 Room Type) including partial interval overlap detection. Invalid edits and invalid saves/exports are blocked.
- **FR-09 Save and Export:** Save approved timetables as JSON and export readable CSV or landscape A4 PDF reports.
- **Section 6 AI-Based Enhancement:** Hybrid AI Timetable Assistant (Gemini / OpenAI-compatible API + built-in offline NLP & gap-reduction optimizer).

---

## Project Structure

```text
Smart University Timetable Generator/
├── README.md
├── requirements.txt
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

---

## Setup & Run Instructions

### 1. Run from Source

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\main.py
```

### 2. Run the Standalone Windows Executable

After building with PyInstaller, launch:

```text
dist\SmartTimetableGenerator.exe
```

To rebuild the `.exe`:

```powershell
.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --name SmartTimetableGenerator --add-data "data/sample_data.json;data" --add-data "assets/uit_logo.png;assets" --paths . src/main.py
```

---

## Running Unit Tests

Core scheduling and validation logic is fully decoupled from PySide6 so tests run headlessly with Python's built-in `unittest` framework:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

---

## AI-Based Enhancement & Correctness Rule

The **AI Assistant** tab supports two modes:

1. **External LLM API (Optional):** Select **Google Gemini API** or **OpenAI-Compatible API** and provide an API key in the UI (or via `GEMINI_API_KEY` / `OPENAI_API_KEY` environment variables).
2. **Offline Smart Assistant (Default fallback):** Works immediately with no API key using structured NLP intent parsing and a gap-reduction optimizer.

**Example prompts:**
- `Move CSE-301 for BS-SE-6A to Thursday afternoon`
- `Move CSE-301P for BS-SE-6B to Friday afternoon`
- `Move CSE-301P for BS-SE-6A to R-301` *(conflict-detection demo — blocked by C-06)*
- `Optimize timetable to reduce gaps for BS-SE-6A`

**How AI Suggestions Are Validated (AI Correctness Rule):**
- AI responses **never** directly modify or overwrite the timetable.
- Every proposed edit (whether from Gemini, OpenAI, or the offline engine) is passed through `TimetableValidator.validate_entry(...)` checking C-01 through C-06.
- Conflicting proposals are flagged red and the **Confirm & Apply** button remains disabled.
- Valid proposals require explicit user confirmation before being applied via `Scheduler.apply_edit(...)`.

---

## Git & GitHub Repository

This project is tracked inside the CSE-301 course repository:

- **Repository:** [https://github.com/BilalDev-Hub/SCD-Labs](https://github.com/BilalDev-Hub/SCD-Labs)
- **Project Path:** `Lab-12-Smart-University-Timetable-Generator/Code/Smart-Timetable-Generator/`
