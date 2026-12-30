"""Time slots, timetable data structures, JSON persistence, and CSV/PDF export."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from .classroom import Classroom
from .course import Course, StudentSection
from .instructor import Instructor

_TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


def parse_time_minutes(time_str: str) -> int:
    """Parse a 24-hour HH:MM string into minutes since midnight."""
    cleaned = time_str.strip()
    match = _TIME_RE.match(cleaned)
    if not match:
        raise ValueError(f"Invalid time format '{time_str}'. Expected 24-hour HH:MM.")
    hours = int(match.group(1))
    minutes = int(match.group(2))
    return hours * 60 + minutes


@dataclass
class TimeSlot:
    """Represents a discrete time interval on a specific working day."""

    slot_id: str
    day: str
    start_time: str
    end_time: str

    def __post_init__(self) -> None:
        self.slot_id = self.slot_id.strip()
        self.day = self.day.strip()
        self.start_time = self.start_time.strip()
        self.end_time = self.end_time.strip()
        if not self.slot_id:
            raise ValueError("Slot ID must not be empty.")
        if not self.day:
            raise ValueError("Day must not be empty.")
        start_min = parse_time_minutes(self.start_time)
        end_min = parse_time_minutes(self.end_time)
        if end_min <= start_min:
            raise ValueError(f"End time '{self.end_time}' must be after start time '{self.start_time}'.")

    @property
    def start_minutes(self) -> int:
        return parse_time_minutes(self.start_time)

    @property
    def end_minutes(self) -> int:
        return parse_time_minutes(self.end_time)

    @property
    def time_label(self) -> str:
        return f"{self.start_time}-{self.end_time}"

    def overlaps_with(self, other: "TimeSlot") -> bool:
        """Return True if two time slots overlap on the same day (including partial overlaps)."""
        if self.day.strip().lower() != other.day.strip().lower():
            return False
        return self.start_minutes < other.end_minutes and other.start_minutes < self.end_minutes

    def to_dict(self) -> dict[str, Any]:
        return {
            "slot_id": self.slot_id,
            "day": self.day,
            "start_time": self.start_time,
            "end_time": self.end_time,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TimeSlot":
        return cls(
            slot_id=str(data["slot_id"]),
            day=str(data["day"]),
            start_time=str(data["start_time"]),
            end_time=str(data["end_time"]),
        )


@dataclass
class TimetableEntry:
    """Represents a single scheduled class session."""

    entry_id: str
    course_code: str
    instructor_id: str
    room_number: str
    section_id: str
    slot_id: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "entry_id": self.entry_id,
            "course_code": self.course_code,
            "instructor_id": self.instructor_id,
            "room_number": self.room_number,
            "section_id": self.section_id,
            "slot_id": self.slot_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TimetableEntry":
        return cls(
            entry_id=str(data["entry_id"]),
            course_code=str(data["course_code"]),
            instructor_id=str(data["instructor_id"]),
            room_number=str(data["room_number"]),
            section_id=str(data["section_id"]),
            slot_id=str(data["slot_id"]),
        )


@dataclass
class Conflict:
    """Describes a detected scheduling constraint violation."""

    constraint_type: str
    message: str
    entry_ids: list[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    """Result returned after validating a timetable edit or AI proposal."""

    is_valid: bool
    conflicts: list[Conflict] = field(default_factory=list)


@dataclass
class Timetable:
    """Collection of scheduled entries along with its overall validity flag."""

    entries: list[TimetableEntry] = field(default_factory=list)
    is_valid: bool = False

    def add_entry(self, entry: TimetableEntry) -> None:
        self.entries.append(entry)

    def update_entry(self, entry_id: str, updates: dict[str, Any]) -> bool:
        entry = self.get_entry(entry_id)
        if entry is None:
            return False
        for key in ("course_code", "instructor_id", "room_number", "section_id", "slot_id"):
            if key in updates and updates[key] is not None:
                setattr(entry, key, str(updates[key]).strip())
        return True

    def remove_entry(self, entry_id: str) -> bool:
        for idx, entry in enumerate(self.entries):
            if entry.entry_id == entry_id:
                del self.entries[idx]
                return True
        return False

    def get_entry(self, entry_id: str) -> Optional[TimetableEntry]:
        for entry in self.entries:
            if entry.entry_id == entry_id:
                return entry
        return None

    def get_entries_by_day(self, day: str, time_slots: Optional[dict[str, TimeSlot]] = None) -> list[TimetableEntry]:
        if time_slots is None:
            return [e for e in self.entries if e.slot_id.upper().startswith(day[:3].upper())]
        target = day.strip().lower()
        day_entries = [
            e for e in self.entries if e.slot_id in time_slots and time_slots[e.slot_id].day.strip().lower() == target
        ]
        day_entries.sort(key=lambda e: time_slots[e.slot_id].start_minutes)
        return day_entries

    def clone(self) -> "Timetable":
        return Timetable(
            entries=[TimetableEntry(**e.to_dict()) for e in self.entries],
            is_valid=self.is_valid,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "entries": [e.to_dict() for e in self.entries],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Timetable":
        return cls(
            entries=[TimetableEntry.from_dict(item) for item in data.get("entries", [])],
            is_valid=bool(data.get("is_valid", False)),
        )


class DataManager:
    """Handles loading/saving JSON datasets and timetables, plus CSV and PDF exports."""

    @staticmethod
    def load_dataset(filepath: str | Path) -> dict[str, Any]:
        path = Path(filepath)
        raw = json.loads(path.read_text(encoding="utf-8"))
        working_days = [str(d).strip() for d in raw.get("working_days", []) if str(d).strip()]
        time_slots = {
            slot.slot_id: slot for slot in (TimeSlot.from_dict(item) for item in raw.get("time_slots", []))
        }
        sections = {
            sec.section_id: sec for sec in (StudentSection.from_dict(item) for item in raw.get("student_sections", []))
        }
        classrooms = {
            room.room_number: room for room in (Classroom.from_dict(item) for item in raw.get("classrooms", []))
        }
        instructors = {
            ins.instructor_id: ins for ins in (Instructor.from_dict(item) for item in raw.get("instructors", []))
        }
        courses = [Course.from_dict(item) for item in raw.get("courses", [])]
        return {
            "working_days": working_days,
            "time_slots": time_slots,
            "sections": sections,
            "classrooms": classrooms,
            "instructors": instructors,
            "courses": courses,
        }

    @staticmethod
    def save_dataset(filepath: str | Path, data: dict[str, Any]) -> None:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "working_days": list(data["working_days"]),
            "time_slots": [s.to_dict() for s in data["time_slots"].values()],
            "student_sections": [sec.to_dict() for sec in data["sections"].values()],
            "classrooms": [r.to_dict() for r in data["classrooms"].values()],
            "instructors": [ins.to_dict() for ins in data["instructors"].values()],
            "courses": [c.to_dict() for c in data["courses"]],
        }
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def save_timetable(filepath: str | Path, timetable: Timetable) -> None:
        if not timetable.is_valid:
            raise ValueError("Cannot save an invalid timetable. Resolve all scheduling conflicts first.")
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(timetable.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def load_timetable(filepath: str | Path) -> Timetable:
        path = Path(filepath)
        raw = json.loads(path.read_text(encoding="utf-8"))
        return Timetable.from_dict(raw)

    @staticmethod
    def export_csv(filepath: str | Path, timetable: Timetable, context: dict[str, Any]) -> None:
        if not timetable.is_valid:
            raise ValueError("Cannot export an invalid timetable to CSV. Resolve all scheduling conflicts first.")

        working_days: list[str] = context.get("working_days", [])
        day_order = {d.lower(): idx for idx, d in enumerate(working_days)}
        slots: dict[str, TimeSlot] = context.get("time_slots", {})
        instructors: dict[str, Instructor] = context.get("instructors", {})
        classrooms: dict[str, Classroom] = context.get("classrooms", {})
        courses_by_key: dict[tuple[str, str], Course] = context.get("courses_by_key", {})

        def sort_key(entry: TimetableEntry) -> tuple[int, int, str, str]:
            slot = slots.get(entry.slot_id)
            if slot is None:
                return (999, 9999, entry.section_id, entry.course_code)
            return (day_order.get(slot.day.lower(), 998), slot.start_minutes, entry.section_id, entry.course_code)

        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "Entry ID",
                "Day",
                "Time",
                "Course Code",
                "Course Title",
                "Section",
                "Instructor",
                "Classroom",
                "Room Type",
            ])
            for entry in sorted(timetable.entries, key=sort_key):
                slot = slots.get(entry.slot_id)
                course = courses_by_key.get((entry.course_code, entry.section_id))
                instructor = instructors.get(entry.instructor_id)
                room = classrooms.get(entry.room_number)
                writer.writerow([
                    entry.entry_id,
                    slot.day if slot else entry.slot_id,
                    slot.time_label if slot else "",
                    entry.course_code,
                    course.title if course else entry.course_code,
                    entry.section_id,
                    instructor.name if instructor else entry.instructor_id,
                    entry.room_number,
                    room.room_type if room else "",
                ])

    @staticmethod
    def export_pdf(
        filepath: str | Path,
        timetable: Timetable,
        context: dict[str, Any],
        logo_path: Optional[str | Path] = None,
    ) -> None:
        if not timetable.is_valid:
            raise ValueError("Cannot export an invalid timetable to PDF. Resolve all scheduling conflicts first.")

        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

        working_days: list[str] = context.get("working_days", [])
        slots: dict[str, TimeSlot] = context.get("time_slots", {})
        instructors: dict[str, Instructor] = context.get("instructors", {})
        courses_by_key: dict[tuple[str, str], Course] = context.get("courses_by_key", {})
        classrooms: dict[str, Classroom] = context.get("classrooms", {})
        sections: dict[str, StudentSection] = context.get("sections", {})

        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(path),
            pagesize=landscape(A4),
            leftMargin=0.4 * inch,
            rightMargin=0.4 * inch,
            topMargin=0.35 * inch,
            bottomMargin=0.35 * inch,
            title="Smart University Weekly Timetable",
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "UITTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#004B93"),
            spaceAfter=2,
        )
        subtitle_style = ParagraphStyle(
            "UITSubtitle",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#475569"),
            spaceAfter=8,
        )
        cell_style = ParagraphStyle(
            "GridCell",
            parent=styles["Normal"],
            fontSize=6.8,
            leading=8.5,
            textColor=colors.HexColor("#0F172A"),
        )
        header_style = ParagraphStyle(
            "GridHeader",
            parent=styles["Normal"],
            fontSize=8.5,
            leading=10,
            textColor=colors.white,
            alignment=1,
        )

        story: list[Any] = []
        logo_file = Path(logo_path) if logo_path else None
        if logo_file and logo_file.is_file():
            img = Image(str(logo_file), width=1.6 * inch, height=0.75 * inch, kind="proportional")
            header_table = Table(
                [[img, Paragraph("<b>Smart University Timetable Generator</b><br/><font size='9' color='#475569'>Weekly Approved Class Schedule</font>", title_style)]],
                colWidths=[1.8 * inch, 8.9 * inch],
            )
            header_table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(header_table)
        else:
            story.append(Paragraph("Smart University Timetable Generator", title_style))
            story.append(Paragraph("Weekly Approved Class Schedule", subtitle_style))

        story.append(Spacer(1, 6))

        # Collect distinct time intervals sorted chronologically
        unique_intervals: list[tuple[int, int, str]] = sorted({
            (s.start_minutes, s.end_minutes, s.time_label) for s in slots.values()
        })
        grid_lookup: dict[tuple[str, str], list[TimetableEntry]] = {}
        for entry in timetable.entries:
            slot = slots.get(entry.slot_id)
            if slot is None:
                continue
            key = (slot.time_label, slot.day.lower())
            grid_lookup.setdefault(key, []).append(entry)

        total_width = doc.width
        time_col_w = 0.9 * inch
        day_col_w = (total_width - time_col_w) / max(len(working_days), 1)
        col_widths = [time_col_w] + [day_col_w] * len(working_days)

        grid_data: list[list[Any]] = [
            [Paragraph("<b>Time</b>", header_style)] + [Paragraph(f"<b>{d}</b>", header_style) for d in working_days]
        ]

        for _, _, label in unique_intervals:
            row: list[Any] = [Paragraph(f"<b>{label}</b>", cell_style)]
            for day in working_days:
                entries = grid_lookup.get((label, day.lower()), [])
                if not entries:
                    row.append(Paragraph("<font color='#94A3B8'>Free</font>", cell_style))
                else:
                    parts: list[str] = []
                    for e in entries:
                        ins = instructors.get(e.instructor_id)
                        ins_name = ins.name if ins else e.instructor_id
                        parts.append(
                            f"<b>{e.course_code}</b> ({e.section_id})<br/>"
                            f"{ins_name}<br/>"
                            f"<font color='#004B93'>Room: {e.room_number}</font>"
                        )
                    row.append(Paragraph("<br/>---<br/>".join(parts), cell_style))
            grid_data.append(row)

        grid_table = Table(grid_data, colWidths=col_widths, repeatRows=1)
        grid_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#004B93")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(grid_table)
        story.append(Spacer(1, 14))

        # Course Summary Table
        story.append(Paragraph("<b>Course Summary</b>", ParagraphStyle(
            "SummaryHeading", parent=styles["Heading3"], fontSize=11, textColor=colors.HexColor("#004B93"), spaceAfter=4
        )))
        summary_data: list[list[str]] = [["Course Code", "Title", "Section", "Students", "Cr. Hrs", "Sessions", "Type", "Instructor", "Rooms Used"]]
        rooms_per_offering: dict[tuple[str, str], list[str]] = {}
        for e in timetable.entries:
            key = (e.course_code, e.section_id)
            lst = rooms_per_offering.setdefault(key, [])
            if e.room_number not in lst:
                lst.append(e.room_number)

        for key in sorted(courses_by_key.keys()):
            course = courses_by_key[key]
            ins = instructors.get(course.instructor_id)
            sec = sections.get(course.section_id)
            rooms_used = ", ".join(rooms_per_offering.get(key, []))
            summary_data.append([
                course.course_code,
                course.title,
                course.section_id,
                str(sec.student_count if sec else "-"),
                str(course.credit_hours),
                str(course.weekly_sessions),
                "Lab" if course.requires_lab else "Lecture",
                ins.name if ins else course.instructor_id,
                rooms_used or "-",
            ])

        summary_widths = [0.85 * inch, 2.35 * inch, 0.85 * inch, 0.65 * inch, 0.55 * inch, 0.65 * inch, 0.65 * inch, 2.2 * inch, total_width - 8.75 * inch]
        summary_table = Table(summary_data, colWidths=summary_widths, repeatRows=1)
        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(summary_table)

        # Keep unused variable quiet (room type info available in context)
        _ = classrooms
        doc.build(story)
