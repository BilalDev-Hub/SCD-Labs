"""Scheduling engine and UI-independent conflict validator (C-01 through C-06)."""

from __future__ import annotations

from typing import Any, Optional

from .classroom import Classroom
from .course import Course, StudentSection
from .instructor import Instructor
from .timetable import Conflict, TimeSlot, Timetable, TimetableEntry, ValidationResult


class TimetableValidator:
    """Validates timetable entries and complete schedules against all Lab 12 constraints."""

    def _slots_overlap(self, slot_a_id: str, slot_b_id: str, slots: dict[str, TimeSlot]) -> bool:
        if slot_a_id == slot_b_id:
            return True
        slot_a = slots.get(slot_a_id)
        slot_b = slots.get(slot_b_id)
        if slot_a is None or slot_b is None:
            return False
        return slot_a.overlaps_with(slot_b)

    def check_instructor_conflict(
        self,
        entry: TimetableEntry,
        existing: list[TimetableEntry],
        slots: dict[str, TimeSlot],
    ) -> list[Conflict]:
        """C-01: An instructor cannot teach two classes in overlapping time slots."""
        conflicts: list[Conflict] = []
        slot = slots.get(entry.slot_id)
        slot_desc = f"{slot.day} {slot.time_label}" if slot else entry.slot_id
        for other in existing:
            if other.entry_id == entry.entry_id:
                continue
            if other.instructor_id == entry.instructor_id and self._slots_overlap(entry.slot_id, other.slot_id, slots):
                conflicts.append(Conflict(
                    constraint_type="C-01 Instructor Conflict",
                    message=(
                        f"Instructor '{entry.instructor_id}' is already scheduled for "
                        f"{other.course_code} ({other.section_id}) at {slot_desc}."
                    ),
                    entry_ids=[entry.entry_id, other.entry_id],
                ))
        return conflicts

    def check_room_conflict(
        self,
        entry: TimetableEntry,
        existing: list[TimetableEntry],
        slots: dict[str, TimeSlot],
    ) -> list[Conflict]:
        """C-02: A classroom cannot host two classes in overlapping time slots."""
        conflicts: list[Conflict] = []
        slot = slots.get(entry.slot_id)
        slot_desc = f"{slot.day} {slot.time_label}" if slot else entry.slot_id
        for other in existing:
            if other.entry_id == entry.entry_id:
                continue
            if other.room_number == entry.room_number and self._slots_overlap(entry.slot_id, other.slot_id, slots):
                conflicts.append(Conflict(
                    constraint_type="C-02 Room Conflict",
                    message=(
                        f"Room '{entry.room_number}' is already booked for "
                        f"{other.course_code} ({other.section_id}) at {slot_desc}."
                    ),
                    entry_ids=[entry.entry_id, other.entry_id],
                ))
        return conflicts

    def check_section_conflict(
        self,
        entry: TimetableEntry,
        existing: list[TimetableEntry],
        slots: dict[str, TimeSlot],
    ) -> list[Conflict]:
        """C-03: A student section cannot attend two classes in overlapping time slots."""
        conflicts: list[Conflict] = []
        slot = slots.get(entry.slot_id)
        slot_desc = f"{slot.day} {slot.time_label}" if slot else entry.slot_id
        for other in existing:
            if other.entry_id == entry.entry_id:
                continue
            if other.section_id == entry.section_id and self._slots_overlap(entry.slot_id, other.slot_id, slots):
                conflicts.append(Conflict(
                    constraint_type="C-03 Section Conflict",
                    message=(
                        f"Section '{entry.section_id}' already has "
                        f"{other.course_code} in {other.room_number} at {slot_desc}."
                    ),
                    entry_ids=[entry.entry_id, other.entry_id],
                ))
        return conflicts

    def check_instructor_availability(
        self,
        entry: TimetableEntry,
        instructor: Instructor,
    ) -> Optional[Conflict]:
        """C-04: A class must be scheduled when its assigned instructor is available."""
        if not instructor.is_available(entry.slot_id):
            return Conflict(
                constraint_type="C-04 Instructor Availability",
                message=(
                    f"Instructor '{instructor.name}' ({instructor.instructor_id}) is not available "
                    f"at slot '{entry.slot_id}' for {entry.course_code} ({entry.section_id})."
                ),
                entry_ids=[entry.entry_id],
            )
        return None

    def check_room_capacity(
        self,
        entry: TimetableEntry,
        room: Classroom,
        section: StudentSection,
    ) -> Optional[Conflict]:
        """C-05: Assigned classroom must have sufficient capacity for the student section."""
        if room.capacity < section.student_count:
            return Conflict(
                constraint_type="C-05 Room Capacity",
                message=(
                    f"Room '{room.room_number}' (capacity {room.capacity}) cannot accommodate "
                    f"section '{section.section_id}' ({section.student_count} students)."
                ),
                entry_ids=[entry.entry_id],
            )
        return None

    def check_room_type(
        self,
        entry: TimetableEntry,
        course: Course,
        room: Classroom,
    ) -> Optional[Conflict]:
        """C-06: A laboratory course must be assigned to a laboratory room."""
        if course.requires_lab and room.room_type != "lab":
            return Conflict(
                constraint_type="C-06 Room Type",
                message=(
                    f"Lab course '{course.course_code}' ({course.section_id}) requires a lab room, "
                    f"but '{room.room_number}' is a '{room.room_type}' room."
                ),
                entry_ids=[entry.entry_id],
            )
        return None

    def validate_entry(
        self,
        entry: TimetableEntry,
        existing: list[TimetableEntry],
        context: dict[str, Any],
    ) -> list[Conflict]:
        """Validate a single entry against references, C-01..C-06, and existing entries."""
        conflicts: list[Conflict] = []
        slots: dict[str, TimeSlot] = context.get("time_slots", {})
        instructors: dict[str, Instructor] = context.get("instructors", {})
        classrooms: dict[str, Classroom] = context.get("classrooms", {})
        sections: dict[str, StudentSection] = context.get("sections", {})
        courses_by_key: dict[tuple[str, str], Course] = context.get("courses_by_key", {})

        slot = slots.get(entry.slot_id)
        instructor = instructors.get(entry.instructor_id)
        room = classrooms.get(entry.room_number)
        section = sections.get(entry.section_id)
        course = courses_by_key.get((entry.course_code, entry.section_id))

        if slot is None:
            conflicts.append(Conflict("Invalid Reference", f"Time slot '{entry.slot_id}' does not exist.", [entry.entry_id]))
        if instructor is None:
            conflicts.append(Conflict("Invalid Reference", f"Instructor '{entry.instructor_id}' does not exist.", [entry.entry_id]))
        if room is None:
            conflicts.append(Conflict("Invalid Reference", f"Classroom '{entry.room_number}' does not exist.", [entry.entry_id]))
        if section is None:
            conflicts.append(Conflict("Invalid Reference", f"Student section '{entry.section_id}' does not exist.", [entry.entry_id]))
        if course is None:
            conflicts.append(Conflict("Invalid Reference", f"Course '{entry.course_code}' for section '{entry.section_id}' does not exist.", [entry.entry_id]))

        if conflicts:
            return conflicts

        conflicts.extend(self.check_instructor_conflict(entry, existing, slots))
        conflicts.extend(self.check_room_conflict(entry, existing, slots))
        conflicts.extend(self.check_section_conflict(entry, existing, slots))

        c4 = self.check_instructor_availability(entry, instructor)  # type: ignore[arg-type]
        if c4:
            conflicts.append(c4)
        c5 = self.check_room_capacity(entry, room, section)  # type: ignore[arg-type]
        if c5:
            conflicts.append(c5)
        c6 = self.check_room_type(entry, course, room)  # type: ignore[arg-type]
        if c6:
            conflicts.append(c6)

        return conflicts

    def validate_timetable(self, timetable: Timetable, context: dict[str, Any]) -> list[Conflict]:
        """Validate every entry in the timetable, deduplicating symmetric pairwise conflicts."""
        conflicts: list[Conflict] = []
        seen_keys: set[tuple[str, tuple[str, ...]]] = set()

        for idx, entry in enumerate(timetable.entries):
            prior_entries = timetable.entries[:idx]
            entry_conflicts = self.validate_entry(entry, prior_entries, context)
            for conflict in entry_conflicts:
                key = (conflict.constraint_type, tuple(sorted(conflict.entry_ids)))
                if key not in seen_keys:
                    seen_keys.add(key)
                    conflicts.append(conflict)
        return conflicts


class Scheduler:
    """Generates conflict-free weekly timetables and validates manual edits."""

    def __init__(
        self,
        courses: list[Course],
        instructors: dict[str, Instructor],
        classrooms: dict[str, Classroom],
        sections: dict[str, StudentSection],
        time_slots: dict[str, TimeSlot],
        working_days: Optional[list[str]] = None,
    ) -> None:
        self.courses = list(courses)
        self.instructors = dict(instructors)
        self.classrooms = dict(classrooms)
        self.sections = dict(sections)
        self.time_slots = dict(time_slots)
        if working_days is not None:
            self.working_days = list(working_days)
        else:
            seen_days: list[str] = []
            for slot in self.time_slots.values():
                if slot.day not in seen_days:
                    seen_days.append(slot.day)
            self.working_days = seen_days
        self.validator = TimetableValidator()
        self.last_conflicts: list[Conflict] = []

    def get_context(self) -> dict[str, Any]:
        return {
            "working_days": self.working_days,
            "time_slots": self.time_slots,
            "instructors": self.instructors,
            "classrooms": self.classrooms,
            "sections": self.sections,
            "courses": self.courses,
            "courses_by_key": {c.offering_key: c for c in self.courses},
        }

    def validate_inputs(self) -> list[str]:
        """Validate dataset consistency prior to running timetable generation."""
        errors: list[str] = []
        if not self.courses:
            errors.append("No courses are defined.")
        if not self.instructors:
            errors.append("No instructors are defined.")
        if not self.classrooms:
            errors.append("No classrooms are defined.")
        if not self.sections:
            errors.append("No student sections are defined.")
        if not self.time_slots:
            errors.append("No time slots are defined.")
        if errors:
            return errors

        seen_offerings: set[tuple[str, str]] = set()
        instructor_demand: dict[str, int] = {}
        section_demand: dict[str, int] = {}

        for course in self.courses:
            if course.offering_key in seen_offerings:
                errors.append(
                    f"Duplicate course offering: '{course.course_code}' for section '{course.section_id}'."
                )
            seen_offerings.add(course.offering_key)

            instructor = self.instructors.get(course.instructor_id)
            if instructor is None:
                errors.append(
                    f"Course '{course.course_code}' ({course.section_id}) references missing instructor '{course.instructor_id}'."
                )
            else:
                instructor_demand[instructor.instructor_id] = (
                    instructor_demand.get(instructor.instructor_id, 0) + course.weekly_sessions
                )

            section = self.sections.get(course.section_id)
            if section is None:
                errors.append(
                    f"Course '{course.course_code}' references missing section '{course.section_id}'."
                )
            else:
                section_demand[section.section_id] = (
                    section_demand.get(section.section_id, 0) + course.weekly_sessions
                )
                suitable_rooms = [
                    r for r in self.classrooms.values()
                    if r.is_suitable_for(course.requires_lab, section.student_count)
                ]
                if not suitable_rooms:
                    kind = "lab" if course.requires_lab else "lecture/lab"
                    errors.append(
                        f"No suitable {kind} room with capacity >= {section.student_count} "
                        f"for '{course.course_code}' ({course.section_id})."
                    )

        for iid, needed in instructor_demand.items():
            ins = self.instructors[iid]
            valid_avail = [sid for sid in ins.available_slots if sid in self.time_slots]
            if len(valid_avail) < needed:
                errors.append(
                    f"Instructor '{ins.name}' ({iid}) requires {needed} slots but only has {len(valid_avail)} valid available slot(s)."
                )

        for sid, needed in section_demand.items():
            if len(self.time_slots) < needed:
                errors.append(
                    f"Section '{sid}' requires {needed} sessions but only {len(self.time_slots)} time slot(s) exist."
                )

        return errors

    def _slot_sort_key(self, slot: TimeSlot) -> tuple[int, int, str]:
        day_order = {d.lower(): idx for idx, d in enumerate(self.working_days)}
        return (day_order.get(slot.day.lower(), 999), slot.start_minutes, slot.slot_id)

    def generate_timetable(self) -> Timetable:
        """Automatically generate a conflict-free weekly timetable via backtracking."""
        timetable = Timetable(entries=[], is_valid=False)
        self.last_conflicts = []

        input_errors = self.validate_inputs()
        if input_errors:
            self.last_conflicts = [Conflict("Input Validation Error", msg, []) for msg in input_errors]
            return timetable

        context = self.get_context()
        ordered_slots = sorted(self.time_slots.values(), key=self._slot_sort_key)

        # Build session tasks (one per weekly session per course offering)
        tasks: list[tuple[Course, int]] = []
        for course in self.courses:
            for session_num in range(1, course.weekly_sessions + 1):
                tasks.append((course, session_num))

        # Most Constrained Variable (MCV): fewest valid (slot, room) combinations first
        def option_count(task: tuple[Course, int]) -> tuple[int, int, str, str]:
            course = task[0]
            ins = self.instructors[course.instructor_id]
            sec = self.sections[course.section_id]
            avail_slots = sum(1 for s in ordered_slots if ins.is_available(s.slot_id))
            rooms = sum(1 for r in self.classrooms.values() if r.is_suitable_for(course.requires_lab, sec.student_count))
            return (avail_slots * rooms, 0 if course.requires_lab else 1, course.course_code, course.section_id)

        tasks.sort(key=option_count)

        # Precompute suitable rooms per course offering (prefer lecture rooms for non-lab courses)
        rooms_by_course: dict[tuple[str, str], list[Classroom]] = {}
        for course in self.courses:
            sec = self.sections[course.section_id]
            suitable = [
                r for r in self.classrooms.values()
                if r.is_suitable_for(course.requires_lab, sec.student_count)
            ]
            suitable.sort(key=lambda r: (
                0 if (course.requires_lab or r.room_type == "lecture") else 1,
                r.capacity,
                r.room_number,
            ))
            rooms_by_course[course.offering_key] = suitable

        # Track usage per day for soft day-spreading
        course_day_counts: dict[tuple[str, str, str], int] = {}
        room_usage_counts: dict[str, int] = {r: 0 for r in self.classrooms}

        def backtrack(idx: int) -> bool:
            if idx == len(tasks):
                return True

            course, session_num = tasks[idx]
            ins = self.instructors[course.instructor_id]
            entry_id = f"E-{len(timetable.entries) + 1:03d}"

            candidate_slots = [s for s in ordered_slots if ins.is_available(s.slot_id)]
            # Prefer days where this exact offering isn't already scheduled, then spread across days/times
            candidate_slots.sort(key=lambda s: (
                course_day_counts.get((course.course_code, course.section_id, s.day.lower()), 0),
                sum(1 for e in timetable.entries if self.time_slots[e.slot_id].day.lower() == s.day.lower() and e.section_id == course.section_id),
                self._slot_sort_key(s),
            ))

            candidate_rooms = sorted(
                rooms_by_course[course.offering_key],
                key=lambda r: (
                    0 if (course.requires_lab or r.room_type == "lecture") else 1,
                    room_usage_counts.get(r.room_number, 0),
                    r.capacity,
                    r.room_number,
                ),
            )

            for slot in candidate_slots:
                for room in candidate_rooms:
                    candidate = TimetableEntry(
                        entry_id=entry_id,
                        course_code=course.course_code,
                        instructor_id=course.instructor_id,
                        room_number=room.room_number,
                        section_id=course.section_id,
                        slot_id=slot.slot_id,
                    )
                    if not self.validator.validate_entry(candidate, timetable.entries, context):
                        timetable.entries.append(candidate)
                        day_key = (course.course_code, course.section_id, slot.day.lower())
                        course_day_counts[day_key] = course_day_counts.get(day_key, 0) + 1
                        room_usage_counts[room.room_number] = room_usage_counts.get(room.room_number, 0) + 1

                        if backtrack(idx + 1):
                            return True

                        timetable.entries.pop()
                        course_day_counts[day_key] -= 1
                        room_usage_counts[room.room_number] -= 1

            return False

        solved = backtrack(0)
        if not solved:
            timetable.entries.clear()
            timetable.is_valid = False
            self.last_conflicts = [
                Conflict(
                    "Scheduling Unsatisfiable",
                    "Could not generate a conflict-free timetable with the current rooms, slots, and instructor availability.",
                    [],
                )
            ]
            return timetable

        conflicts = self.validator.validate_timetable(timetable, context)
        timetable.is_valid = len(conflicts) == 0 and len(timetable.entries) == len(tasks)
        self.last_conflicts = conflicts
        return timetable

    def apply_edit(
        self,
        timetable: Timetable,
        entry_id: str,
        new_slot_id: Optional[str] = None,
        new_room_number: Optional[str] = None,
        new_instructor_id: Optional[str] = None,
    ) -> ValidationResult:
        """Validate a proposed manual edit and apply it ONLY if conflict-free."""
        existing_entry = timetable.get_entry(entry_id)
        if existing_entry is None:
            return ValidationResult(
                is_valid=False,
                conflicts=[Conflict("Entry Not Found", f"Timetable entry '{entry_id}' does not exist.", [entry_id])],
            )

        candidate = TimetableEntry(
            entry_id=existing_entry.entry_id,
            course_code=existing_entry.course_code,
            instructor_id=(new_instructor_id.strip() if new_instructor_id else existing_entry.instructor_id),
            room_number=(new_room_number.strip() if new_room_number else existing_entry.room_number),
            section_id=existing_entry.section_id,
            slot_id=(new_slot_id.strip() if new_slot_id else existing_entry.slot_id),
        )

        context = self.get_context()
        conflicts = self.validator.validate_entry(candidate, timetable.entries, context)
        if conflicts:
            return ValidationResult(is_valid=False, conflicts=conflicts)

        # Apply the validated edit
        existing_entry.slot_id = candidate.slot_id
        existing_entry.room_number = candidate.room_number
        existing_entry.instructor_id = candidate.instructor_id

        full_conflicts = self.validator.validate_timetable(timetable, context)
        timetable.is_valid = len(full_conflicts) == 0
        self.last_conflicts = full_conflicts
        return ValidationResult(is_valid=timetable.is_valid, conflicts=full_conflicts)
