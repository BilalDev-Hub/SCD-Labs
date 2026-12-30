"""Unit tests for scheduling generation and constraint validation (Lab 12 Section 10)."""

from __future__ import annotations

import unittest
from pathlib import Path

from src.scheduler import Scheduler, TimetableValidator
from src.timetable import DataManager, TimeSlot, Timetable, TimetableEntry

DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_data.json"


def _make_scheduler() -> Scheduler:
    data = DataManager.load_dataset(DATASET_PATH)
    return Scheduler(
        courses=data["courses"],
        instructors=data["instructors"],
        classrooms=data["classrooms"],
        sections=data["sections"],
        time_slots=data["time_slots"],
        working_days=data["working_days"],
    )


class TestSchedulerAndValidation(unittest.TestCase):
    def setUp(self) -> None:
        self.scheduler = _make_scheduler()
        self.context = self.scheduler.get_context()
        self.validator = TimetableValidator()

    def test_generate_valid_timetable_from_uit_sample_data(self) -> None:
        tt = self.scheduler.generate_timetable()
        expected_sessions = sum(c.weekly_sessions for c in self.scheduler.courses)
        self.assertTrue(tt.is_valid, f"Expected valid timetable, conflicts: {self.scheduler.last_conflicts}")
        self.assertEqual(len(tt.entries), expected_sessions)
        self.assertEqual(len(self.scheduler.last_conflicts), 0)
        self.assertEqual(len(self.validator.validate_timetable(tt, self.context)), 0)

    def test_instructor_overlap_conflict_rejected(self) -> None:
        e1 = TimetableEntry("E-001", "CSE-301", "INS-10", "R-301", "BS-SE-6A", "MON-1")
        e2 = TimetableEntry("E-002", "CSE-301", "INS-10", "R-302", "BS-SE-6B", "MON-1")
        conflicts = self.validator.validate_entry(e2, [e1], self.context)
        types = {c.constraint_type for c in conflicts}
        self.assertIn("C-01 Instructor Conflict", types)

    def test_room_overlap_conflict_rejected(self) -> None:
        e1 = TimetableEntry("E-001", "CSE-301", "INS-10", "R-301", "BS-SE-6A", "TUE-1")
        e2 = TimetableEntry("E-002", "CNS-302", "INS-12", "R-301", "BS-SE-6B", "TUE-1")
        conflicts = self.validator.validate_entry(e2, [e1], self.context)
        types = {c.constraint_type for c in conflicts}
        self.assertIn("C-02 Room Conflict", types)

    def test_section_overlap_conflict_rejected(self) -> None:
        e1 = TimetableEntry("E-001", "CSE-301", "INS-10", "R-301", "BS-SE-6A", "TUE-2")
        e2 = TimetableEntry("E-002", "CNS-302", "INS-12", "R-302", "BS-SE-6A", "TUE-2")
        conflicts = self.validator.validate_entry(e2, [e1], self.context)
        types = {c.constraint_type for c in conflicts}
        self.assertIn("C-03 Section Conflict", types)

    def test_instructor_unavailability_rejected(self) -> None:
        # INS-27 (Mr. Talha Ahmed) is only available Mon/Wed/Fri afternoon slots (5 & 6)
        entry = TimetableEntry("E-001", "CSE-301P", "INS-27", "CS LAB", "BS-SE-6A", "TUE-1")
        conflicts = self.validator.validate_entry(entry, [], self.context)
        types = {c.constraint_type for c in conflicts}
        self.assertIn("C-04 Instructor Availability", types)

    def test_insufficient_room_capacity_rejected(self) -> None:
        # R-202 has capacity 30, BS-SE-6A has 45 students
        entry = TimetableEntry("E-001", "CSE-301", "INS-10", "R-202", "BS-SE-6A", "MON-1")
        conflicts = self.validator.validate_entry(entry, [], self.context)
        types = {c.constraint_type for c in conflicts}
        self.assertIn("C-05 Room Capacity", types)

    def test_unsuitable_room_type_for_lab_rejected(self) -> None:
        # CSE-301P requires a lab room, R-301 is a lecture room
        entry = TimetableEntry("E-001", "CSE-301P", "INS-27", "R-301", "BS-SE-6A", "MON-5")
        conflicts = self.validator.validate_entry(entry, [], self.context)
        types = {c.constraint_type for c in conflicts}
        self.assertIn("C-06 Room Type", types)

    def test_invalid_manual_edit_rejected_and_preserves_state(self) -> None:
        tt = self.scheduler.generate_timetable()
        self.assertTrue(tt.is_valid)
        lab_entry = next(e for e in tt.entries if e.course_code == "CSE-301P")
        original_room = lab_entry.room_number
        original_slot = lab_entry.slot_id

        result = self.scheduler.apply_edit(tt, lab_entry.entry_id, new_room_number="R-301")
        self.assertFalse(result.is_valid)
        self.assertTrue(any(c.constraint_type == "C-06 Room Type" for c in result.conflicts))
        self.assertEqual(lab_entry.room_number, original_room)
        self.assertEqual(lab_entry.slot_id, original_slot)
        self.assertTrue(tt.is_valid)

    def test_valid_manual_edit_accepted(self) -> None:
        tt = self.scheduler.generate_timetable()
        self.assertTrue(tt.is_valid)
        lab_entry = next(e for e in tt.entries if e.course_code == "CSE-301P")
        other_lab = "CL-II" if lab_entry.room_number == "CS LAB" else "CS LAB"

        # Find a free slot where INS-27 is available and other_lab is free
        ins = self.scheduler.instructors["INS-27"]
        target_slot = None
        for sid in ins.available_slots:
            if sid == lab_entry.slot_id:
                continue
            cand = TimetableEntry(lab_entry.entry_id, lab_entry.course_code, "INS-27", other_lab, lab_entry.section_id, sid)
            if not self.validator.validate_entry(cand, tt.entries, self.context):
                target_slot = sid
                break
        self.assertIsNotNone(target_slot)

        result = self.scheduler.apply_edit(tt, lab_entry.entry_id, new_slot_id=target_slot, new_room_number=other_lab)
        self.assertTrue(result.is_valid)
        self.assertEqual(lab_entry.slot_id, target_slot)
        self.assertEqual(lab_entry.room_number, other_lab)

    def test_partial_interval_overlap_detected(self) -> None:
        context = self.scheduler.get_context()
        context["time_slots"] = dict(context["time_slots"])
        context["time_slots"]["LONG-1"] = TimeSlot("LONG-1", "Monday", "09:00", "10:30")
        context["time_slots"]["LONG-2"] = TimeSlot("LONG-2", "Monday", "10:00", "11:00")
        context["instructors"] = dict(context["instructors"])
        context["instructors"]["INS-10"].available_slots = list(context["instructors"]["INS-10"].available_slots) + ["LONG-1", "LONG-2"]

        e1 = TimetableEntry("E-001", "CSE-301", "INS-10", "R-301", "BS-SE-6A", "LONG-1")
        e2 = TimetableEntry("E-002", "CSE-301", "INS-10", "R-302", "BS-SE-6B", "LONG-2")
        conflicts = self.validator.validate_entry(e2, [e1], context)
        self.assertTrue(any(c.constraint_type == "C-01 Instructor Conflict" for c in conflicts))


if __name__ == "__main__":
    unittest.main()
