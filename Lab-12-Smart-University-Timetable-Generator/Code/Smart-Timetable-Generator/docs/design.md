# Software Design Document — Smart University Timetable Generator

**Course:** CSE-301 Software Construction and Development (Fall 2026)  
**Lab:** Lab #12 — Section 7 Software Design Deliverables

---

## 1. Requirements Analysis

See [requirements.md](./requirements.md) for the complete requirements analysis covering:
- **Actors:** Timetable Coordinator (User) and AI Service.
- **Functional Requirements:** FR-01 through FR-09 plus the Section 6 AI-Based Enhancement and AI Correctness Rule.
- **Scheduling Constraints:** C-01 through C-06 plus the time-slot interval overlap rule.
- **Assumptions:** Scope, persistence, dataset source, UI-independent validation, and advisory AI behavior.

---

## 2. Use Case Diagram

![Use Case Diagram](./usecase.png)

Standalone Mermaid file: [usecase.mmd](./usecase.mmd)

```mermaid
flowchart LR
    User["Timetable Coordinator (User)"]
    AI["AI Service"]

    subgraph System["Smart University Timetable Generator"]
        UC1(["Manage Courses (FR-01)"])
        UC2(["Manage Instructors (FR-02)"])
        UC3(["Manage Classrooms (FR-03)"])
        UC4(["Manage Student Sections"])
        UC5(["Define Scheduling Slots (FR-04)"])
        UC6(["Generate Timetable (FR-05)"])
        UC7(["View Timetable (FR-06)"])
        UC8(["Edit Timetable (FR-07)"])
        UC9(["Validate Timetable (FR-08)"])
        UC10(["Save Timetable Data (FR-09)"])
        UC11(["Export Timetable CSV/PDF (FR-09)"])
        UC12(["Use AI Timetable Assistant (Sec 6)"])
    end

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    User --> UC8
    User --> UC10
    User --> UC11
    User --> UC12

    UC12 --> AI

    UC6 -. "«include»" .-> UC9
    UC8 -. "«include»" .-> UC9
    UC12 -. "«include»" .-> UC9
    UC10 -. "«include»" .-> UC9
    UC12 -. "«extend»" .-> UC8
```

### Actor and Use-Case Mapping

| Use Case | Requirement | Primary / Secondary Actor | Relationship |
| :--- | :--- | :--- | :--- |
| Manage Courses | FR-01 | Timetable Coordinator | — |
| Manage Instructors | FR-02 | Timetable Coordinator | — |
| Manage Classrooms | FR-03 | Timetable Coordinator | — |
| Manage Student Sections | Section 7 / C-03 / C-05 | Timetable Coordinator | — |
| Define Scheduling Slots | FR-04 | Timetable Coordinator | — |
| Generate Timetable | FR-05 | Timetable Coordinator | `<<include>>` Validate Timetable |
| View Timetable | FR-06 | Timetable Coordinator | — |
| Edit Timetable | FR-07 | Timetable Coordinator | `<<include>>` Validate Timetable |
| Validate Timetable | FR-08 | Internal (included) | Enforces C-01 through C-06 |
| Save Timetable Data | FR-09 | Timetable Coordinator | `<<include>>` Validate Timetable |
| Export Timetable CSV/PDF | FR-09 | Timetable Coordinator | — |
| Use AI Timetable Assistant | Section 6 | Timetable Coordinator, AI Service | `<<extend>>` Edit Timetable, `<<include>>` Validate Timetable |

---

## 3. Class Diagram

![Class Diagram](./class_diagram.png)

Standalone Mermaid file: [class_diagram.mmd](./class_diagram.mmd)

```mermaid
classDiagram
    class Course {
        +str course_code
        +str title
        +int credit_hours
        +int weekly_sessions
        +str instructor_id
        +str section_id
        +bool requires_lab
        +to_dict() dict
        +from_dict(data: dict) Course
    }

    class Instructor {
        +str instructor_id
        +str name
        +List~str~ assigned_courses
        +List~str~ available_slots
        +is_available(slot_id: str) bool
        +to_dict() dict
        +from_dict(data: dict) Instructor
    }

    class Classroom {
        +str room_number
        +int capacity
        +str room_type
        +is_suitable_for(requires_lab: bool, section_size: int) bool
        +to_dict() dict
        +from_dict(data: dict) Classroom
    }

    class StudentSection {
        +str section_id
        +str name
        +int student_count
        +to_dict() dict
        +from_dict(data: dict) StudentSection
    }

    class TimeSlot {
        +str slot_id
        +str day
        +str start_time
        +str end_time
        +overlaps_with(other: TimeSlot) bool
        +to_dict() dict
        +from_dict(data: dict) TimeSlot
    }

    class TimetableEntry {
        +str entry_id
        +str course_code
        +str instructor_id
        +str room_number
        +str section_id
        +str slot_id
        +to_dict() dict
        +from_dict(data: dict) TimetableEntry
    }

    class Conflict {
        +str constraint_type
        +str message
        +List~str~ entry_ids
    }

    class Timetable {
        +List~TimetableEntry~ entries
        +bool is_valid
        +add_entry(entry: TimetableEntry) void
        +update_entry(entry_id: str, updates: dict) bool
        +remove_entry(entry_id: str) bool
        +get_entry(entry_id: str) TimetableEntry
        +get_entries_by_day(day: str) List~TimetableEntry~
        +to_dict() dict
        +from_dict(data: dict) Timetable
    }

    class TimetableValidator {
        +validate_timetable(timetable: Timetable, context: dict) List~Conflict~
        +validate_entry(entry: TimetableEntry, existing: List~TimetableEntry~, context: dict) List~Conflict~
        +check_instructor_conflict(entry: TimetableEntry, existing: List~TimetableEntry~, slots: dict) List~Conflict~
        +check_room_conflict(entry: TimetableEntry, existing: List~TimetableEntry~, slots: dict) List~Conflict~
        +check_section_conflict(entry: TimetableEntry, existing: List~TimetableEntry~, slots: dict) List~Conflict~
        +check_instructor_availability(entry: TimetableEntry, instructor: Instructor) Conflict
        +check_room_capacity(entry: TimetableEntry, room: Classroom, section: StudentSection) Conflict
        +check_room_type(entry: TimetableEntry, course: Course, room: Classroom) Conflict
    }

    class Scheduler {
        +List~Course~ courses
        +Dict~str, Instructor~ instructors
        +Dict~str, Classroom~ classrooms
        +Dict~str, StudentSection~ sections
        +Dict~str, TimeSlot~ time_slots
        +TimetableValidator validator
        +generate_timetable() Timetable
        +apply_edit(timetable: Timetable, entry_id: str, new_slot_id: str, new_room_number: str, new_instructor_id: str) ValidationResult
    }

    class DataManager {
        +load_dataset(filepath: str) dict
        +save_dataset(filepath: str, data: dict) void
        +save_timetable(filepath: str, timetable: Timetable) void
        +load_timetable(filepath: str) Timetable
        +export_csv(filepath: str, timetable: Timetable) void
        +export_pdf(filepath: str, timetable: Timetable) void
    }

    class AIAssistant {
        +str provider
        +propose_change(request_text: str, timetable: Timetable, context: dict) dict
        +validate_proposal(proposal: dict, timetable: Timetable, validator: TimetableValidator) List~Conflict~
    }

    Timetable "1" *-- "0..*" TimetableEntry : contains
    Scheduler "1" *-- "1" TimetableValidator : uses
    Scheduler "1" o-- "0..*" Course : schedules
    Scheduler "1" o-- "0..*" Instructor : references
    Scheduler "1" o-- "0..*" Classroom : references
    Scheduler "1" o-- "0..*" StudentSection : references
    Scheduler "1" o-- "0..*" TimeSlot : references
    Scheduler ..> Timetable : produces
    TimetableValidator ..> Conflict : returns
    TimetableValidator ..> Timetable : validates
    TimetableValidator ..> TimeSlot : checks overlap
    TimetableValidator ..> Instructor : checks availability
    TimetableValidator ..> Classroom : checks type & capacity
    TimetableValidator ..> StudentSection : checks size
    TimetableValidator ..> Course : checks lab req
    Instructor "1" --> "0..*" Course : teaches
    StudentSection "1" --> "0..*" Course : enrolls in
    TimetableEntry "0..*" --> "1" Course : schedules
    TimetableEntry "0..*" --> "1" Instructor : taught by
    TimetableEntry "0..*" --> "1" Classroom : held in
    TimetableEntry "0..*" --> "1" StudentSection : for section
    TimetableEntry "0..*" --> "1" TimeSlot : placed in
    DataManager ..> Timetable : persists/exports
    AIAssistant ..> Timetable : proposes edit for
    AIAssistant ..> TimetableValidator : validates via
```

### Module-to-Class Mapping (Aligned with Lab 12 Section 8)

| Planned Module | Classes | Responsibility |
| :--- | :--- | :--- |
| `src/course.py` | `Course`, `StudentSection` | Course offering definitions and student section sizes. |
| `src/instructor.py` | `Instructor` | Instructor records, assigned courses, and available slot IDs. |
| `src/classroom.py` | `Classroom` | Room records, capacity checks, and lecture/lab room type checks. |
| `src/timetable.py` | `TimeSlot`, `TimetableEntry`, `Conflict`, `Timetable`, `DataManager` | Time-slot overlap logic, schedule structure, JSON persistence, and CSV/PDF export. |
| `src/scheduler.py` | `TimetableValidator`, `Scheduler` | Constraint checking (C-01 to C-06), automatic timetable generation, and edit validation. |
| `src/ai_assistant.py` | `AIAssistant` | Natural-language request parsing/AI proposal creation and validation routing. |
| `src/main.py` | Python Frontend (UI Layer) | User interface connecting CRUD screens, weekly grid view, edit dialog, AI prompt panel, and save/export actions. |

---

## 4. Data Design

### Storage Strategy

- **Input Dataset (`data/sample_data.json`):** Stores working days, discrete time slots, student sections, classrooms, instructors, and course offerings in structured JSON format.
- **Saved Timetable (`data/timetable.json`):** Stores the generated/edited timetable entries and validation flag (`is_valid`) so approved schedules can be reloaded later.
- **Readable Exports:** Generated from a valid `Timetable` object in **CSV** (`.csv`) and **PDF** (`.pdf`) formats (FR-09).
- **Dataset Source:** All **36 faculty members** in `data/sample_data.json` are sourced from the official UIT University Faculty of Computing Sciences directory (`https://uitu.edu.pk/faculty-members-computing-sciences/`). Courses and classrooms reflect UIT University's BS Software Engineering (Fall 2026) schedule, with additional `BS-SE-6B` offerings sharing instructors/labs and a smaller room (`R-202`, capacity 30) to support conflict-detection testing.

### Entity Relationship Diagram

![Data Design ER Diagram](./data_er_diagram.png)

Standalone Mermaid file: [data_er_diagram.mmd](./data_er_diagram.mmd)

```mermaid
erDiagram
    INSTRUCTOR {
        string instructor_id PK
        string name
    }

    STUDENT_SECTION {
        string section_id PK
        string name
        int student_count
    }

    COURSE {
        string course_code PK
        string section_id PK, FK
        string title
        int credit_hours
        int weekly_sessions
        string instructor_id FK
        bool requires_lab
    }

    CLASSROOM {
        string room_number PK
        int capacity
        string room_type
    }

    TIME_SLOT {
        string slot_id PK
        string day
        string start_time
        string end_time
    }

    INSTRUCTOR_AVAILABILITY {
        string instructor_id PK, FK
        string slot_id PK, FK
    }

    TIMETABLE_ENTRY {
        string entry_id PK
        string course_code FK
        string section_id FK
        string instructor_id FK
        string room_number FK
        string slot_id FK
    }

    INSTRUCTOR ||--o{ COURSE : teaches
    STUDENT_SECTION ||--o{ COURSE : takes
    INSTRUCTOR ||--o{ INSTRUCTOR_AVAILABILITY : has
    TIME_SLOT ||--o{ INSTRUCTOR_AVAILABILITY : allows
    COURSE ||--o{ TIMETABLE_ENTRY : scheduled_as
    INSTRUCTOR ||--o{ TIMETABLE_ENTRY : assigned_to
    CLASSROOM ||--o{ TIMETABLE_ENTRY : hosts
    STUDENT_SECTION ||--o{ TIMETABLE_ENTRY : attends
    TIME_SLOT ||--o{ TIMETABLE_ENTRY : occupies
```

### Entity Schemas

#### `working_days` (JSON array of strings)
Ordered list of configured working days (default: `Monday` through `Friday`). Users may add additional days (FR-04).

#### `time_slots`
| Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `slot_id` | `str` | PK, unique | Identifier such as `MON-1`, `TUE-3`. |
| `day` | `str` | Required, in `working_days` | Day of the week. |
| `start_time` | `str` | Required, `HH:MM` (24-hour) | Interval start time. |
| `end_time` | `str` | Required, `HH:MM`, `> start_time` | Interval end time. |

#### `student_sections`
| Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `section_id` | `str` | PK, unique | Section code (e.g., `BS-SE-6A`). |
| `name` | `str` | Required | Descriptive section name. |
| `student_count` | `int` | Required, `> 0` | Expected enrollment size (checked by C-05). |

#### `classrooms`
| Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `room_number` | `str` | PK, unique | Room identifier (e.g., `R-301`, `CS LAB`). |
| `capacity` | `int` | Required, `> 0` | Maximum seating capacity (checked by C-05). |
| `room_type` | `str` | Required, `"lecture"` or `"lab"` | Room category (checked by C-06). |

#### `instructors`
| Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `instructor_id` | `str` | PK, unique | Identifier (e.g., `INS-05`). |
| `name` | `str` | Required | Full faculty name (from UIT University directory). |
| `assigned_courses` | `List[str]` | References `courses.course_code` | Course codes assigned to this instructor. |
| `available_slots` | `List[str]` | References `time_slots.slot_id` | Discrete slot IDs when the instructor is available (checked by C-04). |

*(Note: In the JSON representation, `available_slots` embeds the `INSTRUCTOR_AVAILABILITY` many-to-many join relationship shown in the ER diagram.)*

#### `courses`
| Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `course_code` | `str` | Composite PK | Course code (e.g., `CSE-301`, `CSE-301P`). |
| `section_id` | `str` | Composite PK, FK → `student_sections` | Target student section for this offering. |
| `title` | `str` | Required | Course title. |
| `credit_hours` | `int` | Required, `>= 1` | Credit hours. |
| `weekly_sessions` | `int` | Required, `>= 1` | Number of weekly slots to schedule. |
| `instructor_id` | `str` | FK → `instructors` | Assigned instructor ID. |
| `requires_lab` | `bool` | Required | `true` if the course must be placed in a lab room (C-06). |

#### `timetable` (`data/timetable.json`)
| Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `is_valid` | `bool` | Required | `true` only when zero conflicts are detected by `TimetableValidator`. |
| `entries` | `List[TimetableEntry]` | Required | List of scheduled sessions, each containing `entry_id`, `course_code`, `section_id`, `instructor_id`, `room_number`, and `slot_id`. |

### Sample JSON Structure

```json
{
  "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
  "time_slots": [
    { "slot_id": "MON-1", "day": "Monday", "start_time": "08:30", "end_time": "09:25" }
  ],
  "student_sections": [
    { "section_id": "BS-SE-6A", "name": "BS Software Engineering - Semester VI (Section A)", "student_count": 45 }
  ],
  "classrooms": [
    { "room_number": "R-301", "capacity": 50, "room_type": "lecture" },
    { "room_number": "CS LAB", "capacity": 45, "room_type": "lab" }
  ],
  "instructors": [
    {
      "instructor_id": "INS-27",
      "name": "Mr. Talha Ahmed",
      "assigned_courses": ["CSE-301P"],
      "available_slots": ["MON-5", "MON-6", "WED-5", "WED-6", "FRI-5", "FRI-6"]
    }
  ],
  "courses": [
    {
      "course_code": "CSE-301P",
      "title": "Software Construction and Development Lab",
      "credit_hours": 1,
      "weekly_sessions": 1,
      "instructor_id": "INS-27",
      "section_id": "BS-SE-6A",
      "requires_lab": true
    }
  ]
}
```

---

## 5. Application Flowchart

![Application Flowchart](./flowchart.png)

Standalone Mermaid file: [flowchart.mmd](./flowchart.mmd)

```mermaid
flowchart TD
    Start(["Start Application"]) --> Load["Load Dataset (sample_data.json) or Manage Entities"]
    Load --> Manage["Add / Update / Remove Courses, Instructors, Classrooms, Sections, Time Slots"]
    Manage --> InputValid{"Are inputs valid?"}
    InputValid -- No --> InputErr["Display Input Validation Error"]
    InputErr --> Manage
    InputValid -- Yes --> Generate["Generate Timetable (Scheduler.generate_timetable)"]
    Generate --> ValidateGen["Run Conflict Checker (All 6 Constraints)"]
    ValidateGen --> GenConflict{"Any conflicts detected?"}
    GenConflict -- Yes --> MarkInvalid["Mark Timetable Invalid and Report Conflicts"]
    MarkInvalid --> Manage
    GenConflict -- No --> MarkValid["Mark Timetable Valid and Display Weekly Timetable"]

    MarkValid --> Action{"Select User Action"}

    Action -- Edit Timetable --> EditForm["Select Entry and Enter Proposed Changes"]
    EditForm --> ValidateEdit["Run Conflict Checker on Proposed Edit"]
    ValidateEdit --> EditValid{"Is edit valid?"}
    EditValid -- No --> RejectEdit["Reject Edit and Show Conflict Report"]
    RejectEdit --> MarkValid
    EditValid -- Yes --> ApplyEdit["Apply Edit and Refresh Weekly View"]
    ApplyEdit --> MarkValid

    Action -- AI Assistant --> AIReq["Enter Natural-Language Request"]
    AIReq --> AIPropose["AI Service Generates Structured Proposal"]
    AIPropose --> ValidateAI["Run Conflict Checker on AI Proposal"]
    ValidateAI --> AIValid{"Is proposal valid?"}
    AIValid -- No --> RejectAI["Reject Proposal and Report Conflicts"]
    RejectAI --> MarkValid
    AIValid -- Yes --> ShowProposal["Display Proposal for User Review"]
    ShowProposal --> ConfirmAI{"User confirms proposal?"}
    ConfirmAI -- No --> DiscardAI["Discard AI Proposal"]
    DiscardAI --> MarkValid
    ConfirmAI -- Yes --> ApplyAI["Apply Change and Refresh Weekly View"]
    ApplyAI --> MarkValid

    Action -- Save / Export --> SaveCheck{"Is timetable valid?"}
    SaveCheck -- No --> BlockSave["Block Save/Export and Show Error"]
    BlockSave --> MarkValid
    SaveCheck -- Yes --> SaveOut["Save JSON (timetable.json) and/or Export CSV/PDF"]
    SaveOut --> MarkValid

    Action -- Manage Data --> Manage
    Action -- Exit --> End(["End"])
```

### Flow Summary

1. **Input Loading & Validation:** Loads `data/sample_data.json` (or user-entered entities) and validates required fields, references, capacities, and time-slot intervals before scheduling.
2. **Schedule Generation & Conflict Checking:** Runs `Scheduler.generate_timetable()` followed by `TimetableValidator` against all 6 constraints (C-01 through C-06). If any conflict exists, the schedule is marked invalid and conflicts are reported.
3. **Manual Editing:** Any proposed edit to a class's day, time, classroom, or instructor is validated first. Invalid edits are rejected with a conflict report, leaving the previous valid schedule intact.
4. **AI-Assisted Workflow:** Natural-language requests produce structured proposals via the AI service. Every proposal is checked by `TimetableValidator` and shown for explicit user confirmation before being applied.
5. **Saving & Exporting:** Only a valid timetable (`is_valid = true`) can be saved to `data/timetable.json` or exported to CSV/PDF.
