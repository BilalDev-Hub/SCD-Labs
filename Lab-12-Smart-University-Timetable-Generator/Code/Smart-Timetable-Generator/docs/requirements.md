# Requirements Analysis — Smart University Timetable Generator

**Course:** CSE-301 Software Construction and Development (Fall 2026)  
**Lab:** Lab #12 — Section 7 Deliverable (Requirements Analysis)  
**Target Stack:** Python (both backend and frontend)

---

## 1. Project Overview

The **Smart University Timetable Generator** is a modular Python application that automates the creation, viewing, editing, validation, saving, and exporting of weekly university timetables using course, instructor, classroom, student section, and time-slot data. The application prevents scheduling conflicts by validating every generated schedule, manual edit, and AI-assisted proposal against explicit scheduling constraints. Core scheduling and validation logic is kept separate from the Python user interface so it can be independently tested with Python's `unittest` framework.

---

## 2. Actors

| Actor | Type | Description |
| :--- | :--- | :--- |
| **Timetable Coordinator (User)** | Primary Actor | Manages courses, instructors, classrooms, student sections, and scheduling slots; generates, views, edits, validates, saves, and exports weekly timetables; invokes the AI assistant and reviews/confirms AI suggestions. |
| **AI Service** | Secondary (External) Actor | Receives scheduling context or natural-language timetable modification, generation, or optimization requests and returns structured suggestions. Cannot directly modify or approve a timetable. |

---

## 3. Functional Requirements

| ID | Requirement | Description |
| :--- | :--- | :--- |
| **FR-01** | **Manage Courses** | Allow users to add, view, update, and remove courses. Each course must include course code, title, credit hours, required weekly sessions, assigned instructor, student section, and whether it requires a laboratory room (`requires_lab`). |
| **FR-02** | **Manage Instructors** | Allow users to add, view, update, and remove instructors. Each instructor record must include instructor ID, name, assigned courses, and available days/time slots. |
| **FR-03** | **Manage Classrooms** | Allow users to add, view, update, and remove classrooms. Each classroom record must include room number, capacity, and room type (`lecture` or `lab`). |
| **FR-04** | **Define Scheduling Slots** | Provide configurable working days (such as Monday–Friday, extensible with additional days) and discrete time slots (such as 1-hour / 55-minute intervals; users may define additional days and slots). |
| **FR-05** | **Generate Timetable** | Automatically generate a weekly timetable using course, instructor, classroom, student section, instructor availability, and time-slot information while respecting all scheduling constraints. |
| **FR-06** | **View Timetable** | Display a readable weekly timetable grid. Each entry must show the course, instructor, classroom, section, day, and time. Users must be able to select an entry to edit it. |
| **FR-07** | **Edit Timetable** | Allow users to change a scheduled class's day, time, classroom, or instructor where permitted. Validate every proposed change before accepting it. |
| **FR-08** | **Validate Timetable** | Detect and report scheduling conflicts. Never mark an invalid timetable as valid or save an invalid edit as an approved schedule. |
| **FR-09** | **Save and Export** | Save timetable data for later use (JSON) and export a readable version in CSV or PDF format. |
| **AI-01** | **AI-Based Enhancement** *(Lab 12 Section 6)* | Integrate at least one AI-assisted feature: an **AI Timetable Assistant** (natural-language edit requests such as moving a lecture to another day/time), **AI-Assisted Timetable Generation**, and/or **AI Timetable Optimization** (e.g., reducing gaps between lectures or respecting preferred slots). |

### AI Correctness Rule (Section 6)

- The application's own validation logic remains solely responsible for enforcing all scheduling constraints.
- Never trust an AI-generated timetable or proposed edit without validating it against all applicable constraints.
- AI suggestions must be presented to the user for review and explicit confirmation, and must never silently overwrite an approved timetable.

---

## 4. Scheduling Constraints

| ID | Constraint | Rule |
| :--- | :--- | :--- |
| **C-01** | **Instructor Constraint** | An instructor cannot teach two classes in overlapping time slots. |
| **C-02** | **Room Constraint** | A classroom cannot host two classes in overlapping time slots. |
| **C-03** | **Section Constraint** | A student section cannot attend two classes in overlapping time slots. |
| **C-04** | **Instructor Availability** | A class must be scheduled only during a day/time slot when its assigned instructor is available. |
| **C-05** | **Room Capacity** | The assigned classroom's capacity must be greater than or equal to the expected student section size (`room.capacity >= section.student_count`). |
| **C-06** | **Room Type** | A laboratory course (`requires_lab = true`) must be assigned to a laboratory room (`room_type = "lab"`). |

**Time-Slot Interval Rule:** Each time slot is treated as a discrete interval defined by `day`, `start_time`, and `end_time`. If longer or non-uniform sessions are introduced, partial overlaps between intervals on the same day must also be detected (`start_a < end_b` and `start_b < end_a`).

---

## 5. Assumptions

1. **Single-User Python Application:** Both the backend logic and frontend interface are written in Python and run locally for a single Timetable Coordinator. No authentication, login system, extra user roles, or attendance tracking is included.
2. **Course Offering Uniqueness:** Each course offering targets one student section (uniquely identified by the pair `(course_code, section_id)`) and is assigned to one instructor.
3. **Section Size Tracking:** Each student section has an expected student count (`student_count`) used to enforce room capacity (C-05).
4. **Local File Persistence:** Entity data is stored in `data/sample_data.json` and saved timetables are stored in `data/timetable.json`. Readable exports are generated as CSV or PDF files.
5. **Faculty Dataset Source:** Instructor records are sourced from the official UIT University Faculty of Computing Sciences directory (`https://uitu.edu.pk/faculty-members-computing-sciences/`).
6. **UI-Independent Validation:** Scheduling and conflict-validation logic resides in dedicated Python modules decoupled from the frontend so it can be tested independently with Python's `unittest` framework.
7. **Advisory AI Role:** AI outputs are strictly proposals and never bypass the application's validator or user confirmation step.
