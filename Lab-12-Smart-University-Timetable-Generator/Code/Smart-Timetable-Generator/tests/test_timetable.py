"""Unit tests for TimeSlot, DataManager persistence/export, and AIAssistant validation."""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from src.ai_assistant import AIAssistant, AIProposal
from src.scheduler import Scheduler, TimetableValidator
from src.timetable import DataManager, TimeSlot, Timetable, TimetableEntry

DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_data.json"


class TestTimetableExportAndAI(unittest.TestCase):
    def setUp(self) -> None:
        data = DataManager.load_dataset(DATASET_PATH)
        self.scheduler = Scheduler(
            courses=data["courses"],
            instructors=data["instructors"],
            classrooms=data["classrooms"],
            sections=data["sections"],
            time_slots=data["time_slots"],
            working_days=data["working_days"],
        )
        self.context = self.scheduler.get_context()
        self.validator = TimetableValidator()

    def test_timeslot_overlap_logic(self) -> None:
        s1 = TimeSlot("S1", "Monday", "08:30", "09:25")
        s2 = TimeSlot("S2", "Monday", "09:25", "10:20")
        s3 = TimeSlot("S3", "Monday", "09:00", "10:00")
        s4 = TimeSlot("S4", "Tuesday", "08:30", "09:25")
        self.assertFalse(s1.overlaps_with(s2))  # Adjacent boundary does not overlap
        self.assertTrue(s1.overlaps_with(s3))   # Partial overlap
        self.assertFalse(s1.overlaps_with(s4))  # Different day

    def test_invalid_timetable_cannot_be_saved_or_exported(self) -> None:
        invalid_tt = Timetable(
            entries=[TimetableEntry("E-001", "CSE-301", "INS-10", "R-301", "BS-SE-6A", "MON-1")],
            is_valid=False,
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with self.assertRaises(ValueError):
                DataManager.save_timetable(tmp_path / "bad.json", invalid_tt)
            with self.assertRaises(ValueError):
                DataManager.export_csv(tmp_path / "bad.csv", invalid_tt, self.context)
            with self.assertRaises(ValueError):
                DataManager.export_pdf(tmp_path / "bad.pdf", invalid_tt, self.context)

    def test_save_load_json_and_export_csv_and_pdf(self) -> None:
        tt = self.scheduler.generate_timetable()
        self.assertTrue(tt.is_valid)
        logo = Path(__file__).resolve().parent.parent / "assets" / "uit_logo.png"

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            json_file = tmp_path / "timetable.json"
            csv_file = tmp_path / "timetable.csv"
            pdf_file = tmp_path / "timetable.pdf"

            DataManager.save_timetable(json_file, tt)
            reloaded = DataManager.load_timetable(json_file)
            self.assertTrue(reloaded.is_valid)
            self.assertEqual(len(reloaded.entries), len(tt.entries))

            DataManager.export_csv(csv_file, tt, self.context)
            with csv_file.open("r", encoding="utf-8-sig") as handle:
                rows = list(csv.reader(handle))
            self.assertEqual(len(rows), len(tt.entries) + 1)
            self.assertEqual(rows[0][0], "Entry ID")

            DataManager.export_pdf(pdf_file, tt, self.context, logo_path=logo if logo.is_file() else None)
            pdf_bytes = pdf_file.read_bytes()
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
            self.assertGreater(len(pdf_bytes), 2000)

    def test_ai_assistant_valid_move_proposal_and_confirmation(self) -> None:
        tt = self.scheduler.generate_timetable()
        target = next(e for e in tt.entries if e.course_code == "CSE-301" and e.section_id == "BS-SE-6A")
        original_slot = target.slot_id

        assistant = AIAssistant(provider="offline")
        proposal = assistant.propose_change(
            f"Move {target.entry_id} to Thursday afternoon",
            tt,
            self.context,
            self.validator,
        )
        self.assertTrue(proposal.is_valid, f"Proposal conflicts: {proposal.conflicts}")
        # Ensure timetable was NOT mutated before confirmation
        self.assertEqual(tt.get_entry(target.entry_id).slot_id, original_slot)

        result = assistant.apply_confirmed_proposal(proposal, tt, self.scheduler)
        self.assertTrue(result.is_valid)
        self.assertEqual(tt.get_entry(target.entry_id).slot_id, proposal.proposed_slot_id)

    def test_ai_assistant_rejects_conflicting_proposal(self) -> None:
        tt = self.scheduler.generate_timetable()
        lab_entry = next(e for e in tt.entries if e.course_code == "CSE-301P")
        original_room = lab_entry.room_number

        bad_proposal = AIProposal(
            source="offline",
            action="move_entry",
            summary="Invalid lab move",
            explanation="Simulated bad AI suggestion placing lab in lecture room.",
            entry_id=lab_entry.entry_id,
            proposed_slot_id=lab_entry.slot_id,
            proposed_room_number="R-301",
            proposed_instructor_id=lab_entry.instructor_id,
        )
        assistant = AIAssistant(provider="offline")
        conflicts = assistant.validate_proposal(bad_proposal, tt, self.validator, self.context)
        self.assertFalse(bad_proposal.is_valid)
        self.assertTrue(any(c.constraint_type == "C-06 Room Type" for c in conflicts))

        res = assistant.apply_confirmed_proposal(bad_proposal, tt, self.scheduler)
        self.assertFalse(res.is_valid)
        self.assertEqual(tt.get_entry(lab_entry.entry_id).room_number, original_room)

    def test_ai_assistant_gap_optimization_proposal(self) -> None:
        tt = self.scheduler.generate_timetable()
        assistant = AIAssistant(provider="offline")
        proposal = assistant.propose_change(
            "Optimize timetable to reduce gaps for BS-SE-6A",
            tt,
            self.context,
            self.validator,
        )
        self.assertTrue(proposal.is_valid, f"Optimizer returned invalid proposal: {proposal.conflicts}")
        self.assertEqual(proposal.action, "optimize_entry")


if __name__ == "__main__":
    unittest.main()
