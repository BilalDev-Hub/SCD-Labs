"""PySide6 desktop frontend for the Smart University Timetable Generator (Lab #12)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any, Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .ai_assistant import AIAssistant, AIProposal
from .classroom import Classroom
from .course import Course, StudentSection
from .instructor import Instructor
from .scheduler import Scheduler, TimetableValidator
from .timetable import Conflict, DataManager, TimeSlot, Timetable, TimetableEntry

APP_QSS = """
QMainWindow {
    background-color: #F4F6FA;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 9.5pt;
    color: #0F172A;
}
QFrame#HeaderBar {
    background-color: #FFFFFF;
    border-bottom: 2px solid #004B93;
}
QLabel#AppTitle {
    font-size: 16pt;
    font-weight: 700;
    color: #004B93;
}
QLabel#AppSubtitle {
    font-size: 9pt;
    color: #64748B;
}
QLabel#StatusValid {
    background-color: #DCFCE7;
    color: #166534;
    border: 1px solid #86EFAC;
    border-radius: 11px;
    padding: 4px 12px;
    font-weight: 600;
    font-size: 8.5pt;
}
QLabel#StatusInvalid {
    background-color: #FEE2E2;
    color: #991B1B;
    border: 1px solid #FCA5A5;
    border-radius: 11px;
    padding: 4px 12px;
    font-weight: 600;
    font-size: 8.5pt;
}
QLabel#StatusIdle {
    background-color: #E2E8F0;
    color: #334155;
    border: 1px solid #CBD5E1;
    border-radius: 11px;
    padding: 4px 12px;
    font-weight: 600;
    font-size: 8.5pt;
}
QPushButton {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 12px;
    color: #1E293B;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #EFF6FF;
    border-color: #004B93;
    color: #004B93;
}
QPushButton:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border-color: #E2E8F0;
}
QPushButton#PrimaryBtn {
    background-color: #004B93;
    color: #FFFFFF;
    border: 1px solid #004B93;
}
QPushButton#PrimaryBtn:hover {
    background-color: #003B73;
}
QPushButton#SuccessBtn {
    background-color: #15803D;
    color: #FFFFFF;
    border: 1px solid #15803D;
}
QPushButton#SuccessBtn:hover {
    background-color: #166534;
}
QPushButton#DangerBtn {
    background-color: #FFFFFF;
    color: #B91C1C;
    border: 1px solid #FCA5A5;
}
QPushButton#DangerBtn:hover {
    background-color: #FEE2E2;
}
QTabWidget::pane {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    top: -1px;
}
QTabBar::tab {
    background-color: #E2E8F0;
    color: #334155;
    padding: 8px 16px;
    margin-right: 3px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #004B93;
    border: 1px solid #CBD5E1;
    border-bottom: 2px solid #004B93;
}
QGroupBox {
    font-weight: 600;
    color: #1E3A5F;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 10px;
    background-color: #FFFFFF;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}
QTableWidget {
    background-color: #FFFFFF;
    gridline-color: #E2E8F0;
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    selection-background-color: #DBEAFE;
    selection-color: #0F172A;
}
QHeaderView::section {
    background-color: #004B93;
    color: #FFFFFF;
    padding: 6px;
    border: none;
    border-right: 1px solid #1E5FA3;
    font-weight: 600;
}
QLineEdit, QComboBox, QSpinBox, QPlainTextEdit {
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 5px 8px;
    background-color: #FFFFFF;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus {
    border-color: #004B93;
}
"""


def resource_path(relative_path: str) -> Path:
    """Resolve a bundled resource path in both source and PyInstaller frozen modes."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative_path


def writable_data_dir() -> Path:
    """Return a writable data directory (next to .exe when frozen, or repo data/ in dev)."""
    if getattr(sys, "frozen", False):
        data_dir = Path(sys.executable).resolve().parent / "data"
    else:
        data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


# ----------------------------------------------------------------------
# Dialogs
# ----------------------------------------------------------------------


class CourseDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        instructors: dict[str, Instructor],
        sections: dict[str, StudentSection],
        course: Optional[Course] = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Course" if course else "Add Course")
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.code_edit = QLineEdit(course.course_code if course else "")
        self.title_edit = QLineEdit(course.title if course else "")
        self.credit_spin = QSpinBox()
        self.credit_spin.setRange(1, 6)
        self.credit_spin.setValue(course.credit_hours if course else 3)
        self.sessions_spin = QSpinBox()
        self.sessions_spin.setRange(1, 10)
        self.sessions_spin.setValue(course.weekly_sessions if course else 3)

        self.instructor_combo = QComboBox()
        for iid in sorted(instructors.keys()):
            ins = instructors[iid]
            self.instructor_combo.addItem(f"{ins.instructor_id} — {ins.name}", ins.instructor_id)
        if course:
            idx = self.instructor_combo.findData(course.instructor_id)
            if idx >= 0:
                self.instructor_combo.setCurrentIndex(idx)

        self.section_combo = QComboBox()
        for sid in sorted(sections.keys()):
            sec = sections[sid]
            self.section_combo.addItem(f"{sec.section_id} ({sec.student_count} students)", sec.section_id)
        if course:
            idx = self.section_combo.findData(course.section_id)
            if idx >= 0:
                self.section_combo.setCurrentIndex(idx)

        self.lab_check = QCheckBox("Requires Laboratory Room")
        self.lab_check.setChecked(course.requires_lab if course else False)

        form.addRow("Course Code:", self.code_edit)
        form.addRow("Course Title:", self.title_edit)
        form.addRow("Credit Hours:", self.credit_spin)
        form.addRow("Weekly Sessions:", self.sessions_spin)
        form.addRow("Instructor:", self.instructor_combo)
        form.addRow("Student Section:", self.section_combo)
        form.addRow("", self.lab_check)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_course(self) -> Course:
        return Course(
            course_code=self.code_edit.text(),
            title=self.title_edit.text(),
            credit_hours=self.credit_spin.value(),
            weekly_sessions=self.sessions_spin.value(),
            instructor_id=str(self.instructor_combo.currentData() or ""),
            section_id=str(self.section_combo.currentData() or ""),
            requires_lab=self.lab_check.isChecked(),
        )


class InstructorDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        working_days: list[str],
        time_slots: dict[str, TimeSlot],
        instructor: Optional[Instructor] = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Instructor" if instructor else "Add Instructor")
        self.setMinimumSize(680, 480)
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.id_edit = QLineEdit(instructor.instructor_id if instructor else "")
        if instructor:
            self.id_edit.setReadOnly(True)
        self.name_edit = QLineEdit(instructor.name if instructor else "")
        self.courses_edit = QLineEdit(", ".join(instructor.assigned_courses) if instructor else "")
        self.courses_edit.setPlaceholderText("Comma-separated course codes, e.g. CSE-301, CSE-304")
        form.addRow("Instructor ID:", self.id_edit)
        form.addRow("Full Name:", self.name_edit)
        form.addRow("Assigned Courses:", self.courses_edit)
        layout.addLayout(form)

        avail_group = QGroupBox("Available Days / Time Slots")
        avail_layout = QVBoxLayout(avail_group)
        btn_row = QHBoxLayout()
        sel_all_btn = QPushButton("Select All")
        clear_btn = QPushButton("Clear All")
        btn_row.addWidget(sel_all_btn)
        btn_row.addWidget(clear_btn)
        btn_row.addStretch()
        avail_layout.addLayout(btn_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        grid_widget = QWidget()
        grid = QGridLayout(grid_widget)
        self.slot_checks: dict[str, QCheckBox] = {}
        selected_set = set(instructor.available_slots) if instructor else set()

        for col, day in enumerate(working_days):
            lbl = QLabel(day)
            lbl.setStyleSheet("font-weight: 700; color: #004B93;")
            grid.addWidget(lbl, 0, col)
            day_slots = sorted(
                (s for s in time_slots.values() if s.day.lower() == day.lower()),
                key=lambda s: s.start_minutes,
            )
            for row, slot in enumerate(day_slots, start=1):
                cb = QCheckBox(f"{slot.start_time}-{slot.end_time} ({slot.slot_id})")
                cb.setChecked(slot.slot_id in selected_set if instructor else True)
                self.slot_checks[slot.slot_id] = cb
                grid.addWidget(cb, row, col)

        scroll.setWidget(grid_widget)
        avail_layout.addWidget(scroll)
        layout.addWidget(avail_group)

        sel_all_btn.clicked.connect(lambda: [cb.setChecked(True) for cb in self.slot_checks.values()])
        clear_btn.clicked.connect(lambda: [cb.setChecked(False) for cb in self.slot_checks.values()])

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_instructor(self) -> Instructor:
        courses = [c.strip() for c in self.courses_edit.text().split(",") if c.strip()]
        avail = [sid for sid, cb in self.slot_checks.items() if cb.isChecked()]
        return Instructor(
            instructor_id=self.id_edit.text(),
            name=self.name_edit.text(),
            assigned_courses=courses,
            available_slots=avail,
        )


class ClassroomDialog(QDialog):
    def __init__(self, parent: QWidget, room: Optional[Classroom] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Classroom" if room else "Add Classroom")
        self.setMinimumWidth(340)
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.room_edit = QLineEdit(room.room_number if room else "")
        if room:
            self.room_edit.setReadOnly(True)
        self.capacity_spin = QSpinBox()
        self.capacity_spin.setRange(1, 500)
        self.capacity_spin.setValue(room.capacity if room else 45)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["lecture", "lab"])
        if room:
            self.type_combo.setCurrentText(room.room_type)

        form.addRow("Room Number:", self.room_edit)
        form.addRow("Capacity:", self.capacity_spin)
        form.addRow("Room Type:", self.type_combo)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_classroom(self) -> Classroom:
        return Classroom(
            room_number=self.room_edit.text(),
            capacity=self.capacity_spin.value(),
            room_type=self.type_combo.currentText(),
        )


class SectionDialog(QDialog):
    def __init__(self, parent: QWidget, section: Optional[StudentSection] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Student Section" if section else "Add Student Section")
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.id_edit = QLineEdit(section.section_id if section else "")
        if section:
            self.id_edit.setReadOnly(True)
        self.name_edit = QLineEdit(section.name if section else "")
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 300)
        self.count_spin.setValue(section.student_count if section else 45)

        form.addRow("Section ID:", self.id_edit)
        form.addRow("Section Name:", self.name_edit)
        form.addRow("Student Count:", self.count_spin)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_section(self) -> StudentSection:
        return StudentSection(
            section_id=self.id_edit.text(),
            name=self.name_edit.text(),
            student_count=self.count_spin.value(),
        )


class TimeSlotDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        working_days: list[str],
        slot: Optional[TimeSlot] = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Time Slot" if slot else "Add Time Slot")
        self.setMinimumWidth(360)
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.id_edit = QLineEdit(slot.slot_id if slot else "")
        if slot:
            self.id_edit.setReadOnly(True)
        self.day_combo = QComboBox()
        self.day_combo.addItems(working_days)
        if slot:
            self.day_combo.setCurrentText(slot.day)
        self.start_edit = QLineEdit(slot.start_time if slot else "08:30")
        self.start_edit.setPlaceholderText("HH:MM (24-hour)")
        self.end_edit = QLineEdit(slot.end_time if slot else "09:25")
        self.end_edit.setPlaceholderText("HH:MM (24-hour)")

        form.addRow("Slot ID:", self.id_edit)
        form.addRow("Day:", self.day_combo)
        form.addRow("Start Time (HH:MM):", self.start_edit)
        form.addRow("End Time (HH:MM):", self.end_edit)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_slot(self) -> TimeSlot:
        return TimeSlot(
            slot_id=self.id_edit.text(),
            day=self.day_combo.currentText(),
            start_time=self.start_edit.text(),
            end_time=self.end_edit.text(),
        )


class EditEntryDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        entry: TimetableEntry,
        context: dict[str, Any],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Edit Entry — {entry.course_code} ({entry.section_id})")
        self.setMinimumWidth(460)
        layout = QVBoxLayout(self)

        courses_by_key = context["courses_by_key"]
        course = courses_by_key.get((entry.course_code, entry.section_id))
        info = QLabel(
            f"<b>Entry:</b> {entry.entry_id} &nbsp;|&nbsp; "
            f"<b>Course:</b> {entry.course_code} — {course.title if course else ''}<br/>"
            f"<b>Section:</b> {entry.section_id} &nbsp;|&nbsp; "
            f"<b>Lab Required:</b> {'Yes' if course and course.requires_lab else 'No'}"
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        form = QFormLayout()
        working_days = context["working_days"]
        day_order = {d.lower(): idx for idx, d in enumerate(working_days)}
        slots = sorted(
            context["time_slots"].values(),
            key=lambda s: (day_order.get(s.day.lower(), 999), s.start_minutes),
        )
        self.slot_combo = QComboBox()
        for s in slots:
            self.slot_combo.addItem(f"{s.day} {s.time_label} ({s.slot_id})", s.slot_id)
        idx = self.slot_combo.findData(entry.slot_id)
        if idx >= 0:
            self.slot_combo.setCurrentIndex(idx)

        self.room_combo = QComboBox()
        for rnum in sorted(context["classrooms"].keys()):
            r = context["classrooms"][rnum]
            self.room_combo.addItem(f"{r.room_number} ({r.room_type}, cap {r.capacity})", r.room_number)
        idx = self.room_combo.findData(entry.room_number)
        if idx >= 0:
            self.room_combo.setCurrentIndex(idx)

        self.instructor_combo = QComboBox()
        for iid in sorted(context["instructors"].keys()):
            ins = context["instructors"][iid]
            self.instructor_combo.addItem(f"{ins.instructor_id} — {ins.name}", ins.instructor_id)
        idx = self.instructor_combo.findData(entry.instructor_id)
        if idx >= 0:
            self.instructor_combo.setCurrentIndex(idx)

        form.addRow("Day & Time Slot:", self.slot_combo)
        form.addRow("Classroom:", self.room_combo)
        form.addRow("Instructor:", self.instructor_combo)
        layout.addLayout(form)

        note = QLabel("Proposed changes are validated against all 6 scheduling constraints before being accepted.")
        note.setStyleSheet("color: #64748B; font-size: 8.5pt;")
        note.setWordWrap(True)
        layout.addWidget(note)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_values(self) -> tuple[str, str, str]:
        return (
            str(self.slot_combo.currentData()),
            str(self.room_combo.currentData()),
            str(self.instructor_combo.currentData()),
        )


# ----------------------------------------------------------------------
# Main Window
# ----------------------------------------------------------------------


class MainWindow(QMainWindow):
    """Main PySide6 window strictly implementing Lab 12 FR-01..FR-09 and Section 6 AI."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Smart University Timetable Generator — Lab #12")
        self.resize(1280, 800)
        self.setStyleSheet(APP_QSS)

        logo_file = resource_path("assets/uit_logo.png")
        self.logo_path: Optional[Path] = logo_file if logo_file.is_file() else None
        if self.logo_path:
            self.setWindowIcon(QIcon(str(self.logo_path)))

        self.working_days: list[str] = []
        self.time_slots: dict[str, TimeSlot] = {}
        self.sections: dict[str, StudentSection] = {}
        self.classrooms: dict[str, Classroom] = {}
        self.instructors: dict[str, Instructor] = {}
        self.courses: list[Course] = []

        self.timetable = Timetable(entries=[], is_valid=False)
        self.validator = TimetableValidator()
        self.scheduler = self._build_scheduler()
        self.current_proposal: Optional[AIProposal] = None
        self.cell_entries_map: dict[tuple[int, int], list[TimetableEntry]] = {}
        self.current_dataset_path: Optional[Path] = None

        self._build_ui()
        self._load_initial_dataset()

    def _build_scheduler(self) -> Scheduler:
        return Scheduler(
            courses=self.courses,
            instructors=self.instructors,
            classrooms=self.classrooms,
            sections=self.sections,
            time_slots=self.time_slots,
            working_days=self.working_days,
        )

    def _get_context(self) -> dict[str, Any]:
        return self.scheduler.get_context()

    def _sync_scheduler_and_revalidate(self) -> None:
        self.scheduler = self._build_scheduler()
        if self.timetable.entries:
            conflicts = self.validator.validate_timetable(self.timetable, self._get_context())
            self.timetable.is_valid = len(conflicts) == 0
            self.scheduler.last_conflicts = conflicts
        else:
            self.timetable.is_valid = False
            self.scheduler.last_conflicts = []
        self._refresh_all_views()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Header Bar
        header = QFrame()
        header.setObjectName("HeaderBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 10, 16, 10)

        if self.logo_path:
            logo_lbl = QLabel()
            pix = QPixmap(str(self.logo_path)).scaledToHeight(46, Qt.TransformationMode.SmoothTransformation)
            logo_lbl.setPixmap(pix)
            header_layout.addWidget(logo_lbl)
            header_layout.addSpacing(8)

        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        title_lbl = QLabel("Smart University Timetable Generator")
        title_lbl.setObjectName("AppTitle")
        sub_lbl = QLabel("CSE-301 Software Construction & Development — Lab #12")
        sub_lbl.setObjectName("AppSubtitle")
        title_box.addWidget(title_lbl)
        title_box.addWidget(sub_lbl)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        self.status_badge = QLabel("No Timetable Generated")
        self.status_badge.setObjectName("StatusIdle")
        header_layout.addWidget(self.status_badge)
        header_layout.addSpacing(10)

        self.btn_generate = QPushButton("Generate Timetable")
        self.btn_generate.setObjectName("PrimaryBtn")
        self.btn_generate.clicked.connect(self.on_generate_timetable)

        self.btn_validate = QPushButton("Validate")
        self.btn_validate.clicked.connect(self.on_validate_timetable)

        self.btn_load = QPushButton("Load Data")
        self.btn_load.clicked.connect(self.on_load_dataset)

        self.btn_save_json = QPushButton("Save JSON")
        self.btn_save_json.clicked.connect(self.on_save_timetable_json)

        self.btn_export_csv = QPushButton("Export CSV")
        self.btn_export_csv.clicked.connect(self.on_export_csv)

        self.btn_export_pdf = QPushButton("Export PDF")
        self.btn_export_pdf.clicked.connect(self.on_export_pdf)

        for btn in (
            self.btn_generate,
            self.btn_validate,
            self.btn_load,
            self.btn_save_json,
            self.btn_export_csv,
            self.btn_export_pdf,
        ):
            header_layout.addWidget(btn)

        root_layout.addWidget(header)

        # Tabs
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(14, 12, 14, 12)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_timetable_tab(), "Weekly Timetable")
        self.tabs.addTab(self._build_courses_tab(), "Courses")
        self.tabs.addTab(self._build_instructors_tab(), "Instructors")
        self.tabs.addTab(self._build_classrooms_tab(), "Classrooms")
        self.tabs.addTab(self._build_sections_slots_tab(), "Sections & Slots")
        self.tabs.addTab(self._build_ai_tab(), "AI Assistant")
        body_layout.addWidget(self.tabs)
        root_layout.addWidget(body)

    def _build_timetable_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)

        # Filter & action bar
        controls = QHBoxLayout()
        controls.addWidget(QLabel("View Mode:"))
        self.filter_mode_combo = QComboBox()
        self.filter_mode_combo.addItems(["All", "By Section", "By Instructor", "By Classroom"])
        self.filter_mode_combo.currentTextChanged.connect(self._on_filter_mode_changed)
        controls.addWidget(self.filter_mode_combo)

        self.filter_value_combo = QComboBox()
        self.filter_value_combo.setMinimumWidth(220)
        self.filter_value_combo.currentIndexChanged.connect(self._refresh_timetable_grid)
        controls.addWidget(self.filter_value_combo)

        controls.addStretch()
        self.btn_edit_entry = QPushButton("Edit Selected Entry")
        self.btn_edit_entry.clicked.connect(self.on_edit_selected_cell)
        controls.addWidget(self.btn_edit_entry)

        hint = QLabel("Tip: Double-click any scheduled cell to edit.")
        hint.setStyleSheet("color: #64748B; font-size: 8.5pt;")
        controls.addWidget(hint)
        layout.addLayout(controls)

        # Splitter between grid and conflict report
        splitter = QSplitter(Qt.Orientation.Vertical)

        self.timetable_table = QTableWidget()
        self.timetable_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.timetable_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.timetable_table.setWordWrap(True)
        self.timetable_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.timetable_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.timetable_table.cellDoubleClicked.connect(lambda r, c: self.on_edit_cell(r, c))
        splitter.addWidget(self.timetable_table)

        conflict_box = QGroupBox("Validation & Conflict Report")
        conflict_layout = QVBoxLayout(conflict_box)
        self.conflict_list = QListWidget()
        self.conflict_list.setMaximumHeight(140)
        conflict_layout.addWidget(self.conflict_list)
        splitter.addWidget(conflict_box)
        splitter.setSizes([520, 140])

        layout.addWidget(splitter)
        return tab

    def _build_courses_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)

        btn_bar = QHBoxLayout()
        add_btn = QPushButton("Add Course")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self.on_add_course)
        edit_btn = QPushButton("Edit Selected")
        edit_btn.clicked.connect(self.on_edit_course)
        del_btn = QPushButton("Delete Selected")
        del_btn.setObjectName("DangerBtn")
        del_btn.clicked.connect(self.on_delete_course)
        save_ds_btn = QPushButton("Save Dataset JSON")
        save_ds_btn.clicked.connect(self.on_save_dataset)
        for b in (add_btn, edit_btn, del_btn):
            btn_bar.addWidget(b)
        btn_bar.addStretch()
        btn_bar.addWidget(save_ds_btn)
        layout.addLayout(btn_bar)

        self.courses_table = QTableWidget(0, 7)
        self.courses_table.setHorizontalHeaderLabels([
            "Course Code", "Title", "Credit Hours", "Weekly Sessions", "Instructor", "Section", "Lab Required"
        ])
        self.courses_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.courses_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.courses_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.courses_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.courses_table)
        return tab

    def _build_instructors_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)

        btn_bar = QHBoxLayout()
        self.ins_search = QLineEdit()
        self.ins_search.setPlaceholderText("Search instructor by name or ID...")
        self.ins_search.setMaximumWidth(280)
        self.ins_search.textChanged.connect(self._refresh_instructors_table)
        btn_bar.addWidget(self.ins_search)

        add_btn = QPushButton("Add Instructor")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self.on_add_instructor)
        edit_btn = QPushButton("Edit Selected")
        edit_btn.clicked.connect(self.on_edit_instructor)
        del_btn = QPushButton("Delete Selected")
        del_btn.setObjectName("DangerBtn")
        del_btn.clicked.connect(self.on_delete_instructor)
        for b in (add_btn, edit_btn, del_btn):
            btn_bar.addWidget(b)
        btn_bar.addStretch()
        layout.addLayout(btn_bar)

        self.instructors_table = QTableWidget(0, 4)
        self.instructors_table.setHorizontalHeaderLabels([
            "Instructor ID", "Name", "Assigned Courses", "Available Slots"
        ])
        self.instructors_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.instructors_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.instructors_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.instructors_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.instructors_table)
        return tab

    def _build_classrooms_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)

        btn_bar = QHBoxLayout()
        add_btn = QPushButton("Add Classroom")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self.on_add_classroom)
        edit_btn = QPushButton("Edit Selected")
        edit_btn.clicked.connect(self.on_edit_classroom)
        del_btn = QPushButton("Delete Selected")
        del_btn.setObjectName("DangerBtn")
        del_btn.clicked.connect(self.on_delete_classroom)
        for b in (add_btn, edit_btn, del_btn):
            btn_bar.addWidget(b)
        btn_bar.addStretch()
        layout.addLayout(btn_bar)

        self.rooms_table = QTableWidget(0, 3)
        self.rooms_table.setHorizontalHeaderLabels(["Room Number", "Capacity", "Room Type"])
        self.rooms_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.rooms_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.rooms_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.rooms_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.rooms_table)
        return tab

    def _build_sections_slots_tab(self) -> QWidget:
        tab = QWidget()
        layout = QHBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)

        # Left: Student Sections
        sec_box = QGroupBox("Student Sections")
        sec_layout = QVBoxLayout(sec_box)
        sec_btns = QHBoxLayout()
        sec_add = QPushButton("Add Section")
        sec_add.setObjectName("PrimaryBtn")
        sec_add.clicked.connect(self.on_add_section)
        sec_edit = QPushButton("Edit")
        sec_edit.clicked.connect(self.on_edit_section)
        sec_del = QPushButton("Delete")
        sec_del.setObjectName("DangerBtn")
        sec_del.clicked.connect(self.on_delete_section)
        for b in (sec_add, sec_edit, sec_del):
            sec_btns.addWidget(b)
        sec_btns.addStretch()
        sec_layout.addLayout(sec_btns)

        self.sections_table = QTableWidget(0, 3)
        self.sections_table.setHorizontalHeaderLabels(["Section ID", "Name", "Student Count"])
        self.sections_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sections_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.sections_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.sections_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        sec_layout.addWidget(self.sections_table)

        # Right: Working Days & Time Slots
        slot_box = QGroupBox("Working Days & Time Slots (FR-04)")
        slot_layout = QVBoxLayout(slot_box)

        day_row = QHBoxLayout()
        self.days_label = QLabel("Days: —")
        self.days_label.setWordWrap(True)
        add_day_btn = QPushButton("Add Working Day")
        add_day_btn.clicked.connect(self.on_add_working_day)
        day_row.addWidget(self.days_label, 1)
        day_row.addWidget(add_day_btn)
        slot_layout.addLayout(day_row)

        slot_btns = QHBoxLayout()
        slot_add = QPushButton("Add Time Slot")
        slot_add.setObjectName("PrimaryBtn")
        slot_add.clicked.connect(self.on_add_slot)
        slot_edit = QPushButton("Edit")
        slot_edit.clicked.connect(self.on_edit_slot)
        slot_del = QPushButton("Delete")
        slot_del.setObjectName("DangerBtn")
        slot_del.clicked.connect(self.on_delete_slot)
        for b in (slot_add, slot_edit, slot_del):
            slot_btns.addWidget(b)
        slot_btns.addStretch()
        slot_layout.addLayout(slot_btns)

        self.slots_table = QTableWidget(0, 4)
        self.slots_table.setHorizontalHeaderLabels(["Slot ID", "Day", "Start Time", "End Time"])
        self.slots_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.slots_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.slots_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.slots_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        slot_layout.addWidget(self.slots_table)

        layout.addWidget(sec_box, 1)
        layout.addWidget(slot_box, 1)
        return tab

    def _build_ai_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)

        # Provider config
        cfg_box = QGroupBox("AI Provider Configuration (Hybrid API + Offline Fallback)")
        cfg_layout = QGridLayout(cfg_box)

        cfg_layout.addWidget(QLabel("Provider:"), 0, 0)
        self.ai_provider_combo = QComboBox()
        self.ai_provider_combo.addItem("Auto (API if key set, else Offline)", "auto")
        self.ai_provider_combo.addItem("Offline Smart Assistant", "offline")
        self.ai_provider_combo.addItem("Google Gemini API", "gemini")
        self.ai_provider_combo.addItem("OpenAI-Compatible API", "openai")
        cfg_layout.addWidget(self.ai_provider_combo, 0, 1)

        cfg_layout.addWidget(QLabel("API Key:"), 0, 2)
        self.ai_key_edit = QLineEdit()
        self.ai_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.ai_key_edit.setPlaceholderText("Optional if using env var or Offline mode")
        cfg_layout.addWidget(self.ai_key_edit, 0, 3)

        cfg_layout.addWidget(QLabel("Model (optional):"), 1, 0)
        self.ai_model_edit = QLineEdit()
        self.ai_model_edit.setPlaceholderText("e.g. gemini-2.0-flash or gpt-4o-mini")
        cfg_layout.addWidget(self.ai_model_edit, 1, 1)

        cfg_layout.addWidget(QLabel("Base URL (optional):"), 1, 2)
        self.ai_base_url_edit = QLineEdit()
        self.ai_base_url_edit.setPlaceholderText("For OpenAI-compatible/Ollama endpoints")
        cfg_layout.addWidget(self.ai_base_url_edit, 1, 3)
        layout.addWidget(cfg_box)

        # Prompt box
        prompt_box = QGroupBox("Natural-Language Request")
        prompt_layout = QVBoxLayout(prompt_box)

        quick_row = QHBoxLayout()
        quick_row.addWidget(QLabel("Examples:"))
        examples = [
            "Move CSE-301 for BS-SE-6A to Thursday afternoon",
            "Move CSE-301P for BS-SE-6B to Friday afternoon",
            "Move CSE-301P for BS-SE-6A to R-301",
            "Optimize timetable to reduce gaps for BS-SE-6A",
        ]
        for ex in examples:
            btn = QPushButton(ex)
            btn.setStyleSheet("font-size: 8.5pt; padding: 4px 8px;")
            btn.clicked.connect(lambda checked=False, text=ex: self.ai_prompt_edit.setPlainText(text))
            quick_row.addWidget(btn)
        quick_row.addStretch()
        prompt_layout.addLayout(quick_row)

        self.ai_prompt_edit = QPlainTextEdit()
        self.ai_prompt_edit.setPlaceholderText(
            "e.g., Move CSE-301 for BS-SE-6A to Thursday morning\n"
            "or: Change room of CNS-302 BS-SE-6A to R-303\n"
            "or: Optimize timetable to reduce gaps for BS-SE-6A"
        )
        self.ai_prompt_edit.setMaximumHeight(90)
        prompt_layout.addWidget(self.ai_prompt_edit)

        submit_row = QHBoxLayout()
        self.btn_ai_propose = QPushButton("Generate Proposal")
        self.btn_ai_propose.setObjectName("PrimaryBtn")
        self.btn_ai_propose.clicked.connect(self.on_ai_generate_proposal)
        submit_row.addWidget(self.btn_ai_propose)
        rule_lbl = QLabel(
            "AI Correctness Rule: Every AI suggestion is validated by TimetableValidator and requires your confirmation."
        )
        rule_lbl.setStyleSheet("color: #475569; font-size: 8.5pt;")
        submit_row.addWidget(rule_lbl)
        submit_row.addStretch()
        prompt_layout.addLayout(submit_row)
        layout.addWidget(prompt_box)

        # Review & Validation panel
        review_box = QGroupBox("Proposal Review & Validator Check")
        review_layout = QVBoxLayout(review_box)

        self.ai_status_label = QLabel("No proposal yet.")
        self.ai_status_label.setStyleSheet("font-weight: 700; color: #334155;")
        review_layout.addWidget(self.ai_status_label)

        self.ai_detail_view = QPlainTextEdit()
        self.ai_detail_view.setReadOnly(True)
        review_layout.addWidget(self.ai_detail_view)

        action_row = QHBoxLayout()
        self.btn_ai_confirm = QPushButton("Confirm & Apply Proposal")
        self.btn_ai_confirm.setObjectName("SuccessBtn")
        self.btn_ai_confirm.setEnabled(False)
        self.btn_ai_confirm.clicked.connect(self.on_ai_confirm_proposal)

        self.btn_ai_discard = QPushButton("Discard")
        self.btn_ai_discard.setEnabled(False)
        self.btn_ai_discard.clicked.connect(self.on_ai_discard_proposal)

        action_row.addWidget(self.btn_ai_confirm)
        action_row.addWidget(self.btn_ai_discard)
        action_row.addStretch()
        review_layout.addLayout(action_row)
        layout.addWidget(review_box, 1)
        return tab

    # ------------------------------------------------------------------
    # Dataset loading & refresh helpers
    # ------------------------------------------------------------------

    def _load_initial_dataset(self) -> None:
        w_dir = writable_data_dir()
        target = w_dir / "sample_data.json"
        if not target.is_file():
            bundled = resource_path("data/sample_data.json")
            if bundled.is_file():
                shutil.copy2(bundled, target)
        if target.is_file():
            self._load_dataset_from_path(target, show_message=False)

    def _load_dataset_from_path(self, path: Path, show_message: bool = True) -> None:
        try:
            data = DataManager.load_dataset(path)
        except Exception as exc:
            QMessageBox.critical(self, "Load Error", f"Failed to load dataset:\n{exc}")
            return

        self.working_days = data["working_days"]
        self.time_slots = data["time_slots"]
        self.sections = data["sections"]
        self.classrooms = data["classrooms"]
        self.instructors = data["instructors"]
        self.courses = data["courses"]
        self.current_dataset_path = path
        self.timetable = Timetable(entries=[], is_valid=False)
        self.scheduler = self._build_scheduler()
        self.on_ai_discard_proposal()
        self._refresh_all_views()

        if show_message:
            QMessageBox.information(
                self,
                "Dataset Loaded",
                f"Loaded {len(self.courses)} course offerings, {len(self.instructors)} instructors, "
                f"{len(self.classrooms)} classrooms, {len(self.sections)} sections, and {len(self.time_slots)} time slots.",
            )

    def _refresh_all_views(self) -> None:
        self._refresh_status_and_conflicts()
        self._on_filter_mode_changed(self.filter_mode_combo.currentText())
        self._refresh_courses_table()
        self._refresh_instructors_table()
        self._refresh_rooms_table()
        self._refresh_sections_table()
        self._refresh_slots_table()

    def _refresh_status_and_conflicts(self) -> None:
        self.conflict_list.clear()
        if not self.timetable.entries:
            self.status_badge.setText("No Timetable Generated")
            self.status_badge.setObjectName("StatusIdle")
            if self.scheduler.last_conflicts:
                for c in self.scheduler.last_conflicts:
                    self.conflict_list.addItem(f"[{c.constraint_type}] {c.message}")
            else:
                self.conflict_list.addItem("Click 'Generate Timetable' to build a conflict-free weekly schedule.")
        elif self.timetable.is_valid:
            self.status_badge.setText(f"VALID — {len(self.timetable.entries)} sessions, 0 conflicts")
            self.status_badge.setObjectName("StatusValid")
            self.conflict_list.addItem("All 6 scheduling constraints satisfied (0 conflicts).")
        else:
            count = len(self.scheduler.last_conflicts)
            self.status_badge.setText(f"INVALID — {count} conflict(s)")
            self.status_badge.setObjectName("StatusInvalid")
            for c in self.scheduler.last_conflicts:
                self.conflict_list.addItem(f"[{c.constraint_type}] {c.message}")
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)

    def _on_filter_mode_changed(self, mode: str) -> None:
        self.filter_value_combo.blockSignals(True)
        self.filter_value_combo.clear()
        if mode == "All":
            self.filter_value_combo.addItem("All Scheduled Classes", None)
            self.filter_value_combo.setEnabled(False)
        elif mode == "By Section":
            self.filter_value_combo.setEnabled(True)
            for sid in sorted(self.sections.keys()):
                self.filter_value_combo.addItem(f"{sid} — {self.sections[sid].name}", sid)
        elif mode == "By Instructor":
            self.filter_value_combo.setEnabled(True)
            for iid in sorted(self.instructors.keys()):
                self.filter_value_combo.addItem(f"{self.instructors[iid].name} ({iid})", iid)
        elif mode == "By Classroom":
            self.filter_value_combo.setEnabled(True)
            for rnum in sorted(self.classrooms.keys()):
                room = self.classrooms[rnum]
                self.filter_value_combo.addItem(f"{rnum} ({room.room_type}, cap {room.capacity})", rnum)
        self.filter_value_combo.blockSignals(False)
        self._refresh_timetable_grid()

    def _refresh_timetable_grid(self) -> None:
        self.cell_entries_map.clear()
        unique_intervals = sorted({
            (s.start_minutes, s.end_minutes, s.time_label) for s in self.time_slots.values()
        })
        self.timetable_table.setRowCount(len(unique_intervals))
        self.timetable_table.setColumnCount(len(self.working_days))
        self.timetable_table.setHorizontalHeaderLabels(self.working_days)
        self.timetable_table.setVerticalHeaderLabels([iv[2] for iv in unique_intervals])

        mode = self.filter_mode_combo.currentText()
        filter_val = self.filter_value_combo.currentData()

        filtered: list[TimetableEntry] = []
        for entry in self.timetable.entries:
            if mode == "By Section" and entry.section_id != filter_val:
                continue
            if mode == "By Instructor" and entry.instructor_id != filter_val:
                continue
            if mode == "By Classroom" and entry.room_number != filter_val:
                continue
            filtered.append(entry)

        interval_row = {iv[2]: r for r, iv in enumerate(unique_intervals)}
        day_col = {d.lower(): c for c, d in enumerate(self.working_days)}

        for entry in filtered:
            slot = self.time_slots.get(entry.slot_id)
            if slot is None:
                continue
            r = interval_row.get(slot.time_label)
            c = day_col.get(slot.day.lower())
            if r is None or c is None:
                continue
            self.cell_entries_map.setdefault((r, c), []).append(entry)

        courses_by_key = {co.offering_key: co for co in self.courses}
        for r in range(len(unique_intervals)):
            for c in range(len(self.working_days)):
                entries = self.cell_entries_map.get((r, c), [])
                if not entries:
                    item = QTableWidgetItem("Free")
                    item.setForeground(QColor("#94A3B8"))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.timetable_table.setItem(r, c, item)
                else:
                    lines: list[str] = []
                    has_lab = False
                    for e in entries:
                        course = courses_by_key.get((e.course_code, e.section_id))
                        ins = self.instructors.get(e.instructor_id)
                        if course and course.requires_lab:
                            has_lab = True
                        lines.append(
                            f"{e.course_code} — {e.room_number}\n"
                            f"{ins.name if ins else e.instructor_id}\n"
                            f"[{e.section_id}] ({e.entry_id})"
                        )
                    item = QTableWidgetItem("\n──────────\n".join(lines))
                    item.setBackground(QColor("#FEF3C7" if has_lab else "#EFF6FF"))
                    item.setForeground(QColor("#0F172A"))
                    font = QFont("Segoe UI", 8)
                    item.setFont(font)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                    self.timetable_table.setItem(r, c, item)

        self.timetable_table.resizeRowsToContents()

    def _refresh_courses_table(self) -> None:
        self.courses_table.setRowCount(len(self.courses))
        for r, c in enumerate(self.courses):
            ins = self.instructors.get(c.instructor_id)
            ins_label = f"{ins.name} ({c.instructor_id})" if ins else c.instructor_id
            values = [
                c.course_code,
                c.title,
                str(c.credit_hours),
                str(c.weekly_sessions),
                ins_label,
                c.section_id,
                "Yes (Lab)" if c.requires_lab else "No",
            ]
            for col, val in enumerate(values):
                self.courses_table.setItem(r, col, QTableWidgetItem(val))

    def _refresh_instructors_table(self) -> None:
        query = self.ins_search.text().strip().lower() if hasattr(self, "ins_search") else ""
        filtered = [
            ins for ins in sorted(self.instructors.values(), key=lambda i: i.instructor_id)
            if not query or query in ins.name.lower() or query in ins.instructor_id.lower()
        ]
        self.instructors_table.setRowCount(len(filtered))
        for r, ins in enumerate(filtered):
            values = [
                ins.instructor_id,
                ins.name,
                ", ".join(ins.assigned_courses) if ins.assigned_courses else "—",
                f"{len(ins.available_slots)} slot(s)",
            ]
            for col, val in enumerate(values):
                self.instructors_table.setItem(r, col, QTableWidgetItem(val))

    def _refresh_rooms_table(self) -> None:
        rooms = sorted(self.classrooms.values(), key=lambda rm: rm.room_number)
        self.rooms_table.setRowCount(len(rooms))
        for r, rm in enumerate(rooms):
            self.rooms_table.setItem(r, 0, QTableWidgetItem(rm.room_number))
            self.rooms_table.setItem(r, 1, QTableWidgetItem(str(rm.capacity)))
            self.rooms_table.setItem(r, 2, QTableWidgetItem(rm.room_type.capitalize()))

    def _refresh_sections_table(self) -> None:
        secs = sorted(self.sections.values(), key=lambda s: s.section_id)
        self.sections_table.setRowCount(len(secs))
        for r, s in enumerate(secs):
            self.sections_table.setItem(r, 0, QTableWidgetItem(s.section_id))
            self.sections_table.setItem(r, 1, QTableWidgetItem(s.name))
            self.sections_table.setItem(r, 2, QTableWidgetItem(str(s.student_count)))

    def _refresh_slots_table(self) -> None:
        self.days_label.setText("Working Days: " + (", ".join(self.working_days) if self.working_days else "None"))
        day_order = {d.lower(): idx for idx, d in enumerate(self.working_days)}
        slots = sorted(
            self.time_slots.values(),
            key=lambda s: (day_order.get(s.day.lower(), 999), s.start_minutes),
        )
        self.slots_table.setRowCount(len(slots))
        for r, s in enumerate(slots):
            self.slots_table.setItem(r, 0, QTableWidgetItem(s.slot_id))
            self.slots_table.setItem(r, 1, QTableWidgetItem(s.day))
            self.slots_table.setItem(r, 2, QTableWidgetItem(s.start_time))
            self.slots_table.setItem(r, 3, QTableWidgetItem(s.end_time))

    # ------------------------------------------------------------------
    # Timetable actions
    # ------------------------------------------------------------------

    def on_generate_timetable(self) -> None:
        self.scheduler = self._build_scheduler()
        self.timetable = self.scheduler.generate_timetable()
        self.on_ai_discard_proposal()
        self._refresh_status_and_conflicts()
        self._refresh_timetable_grid()
        self.tabs.setCurrentIndex(0)

        if self.timetable.is_valid:
            QMessageBox.information(
                self,
                "Timetable Generated",
                f"Generated a valid, conflict-free weekly timetable with {len(self.timetable.entries)} sessions.",
            )
        else:
            details = "\n".join(f"• [{c.constraint_type}] {c.message}" for c in self.scheduler.last_conflicts)
            QMessageBox.warning(
                self,
                "Generation Failed",
                f"Could not generate a valid timetable:\n\n{details}",
            )

    def on_validate_timetable(self) -> None:
        if not self.timetable.entries:
            QMessageBox.information(self, "Validation", "Generate a timetable first before validating.")
            return
        conflicts = self.validator.validate_timetable(self.timetable, self._get_context())
        self.timetable.is_valid = len(conflicts) == 0
        self.scheduler.last_conflicts = conflicts
        self._refresh_status_and_conflicts()
        if self.timetable.is_valid:
            QMessageBox.information(self, "Validation Passed", "The timetable is valid with 0 conflicts.")
        else:
            details = "\n".join(f"• [{c.constraint_type}] {c.message}" for c in conflicts)
            QMessageBox.warning(self, "Conflicts Detected", f"Found {len(conflicts)} conflict(s):\n\n{details}")

    def on_edit_selected_cell(self) -> None:
        row = self.timetable_table.currentRow()
        col = self.timetable_table.currentColumn()
        if row < 0 or col < 0:
            QMessageBox.information(self, "Edit Entry", "Select a scheduled cell in the weekly timetable grid first.")
            return
        self.on_edit_cell(row, col)

    def on_edit_cell(self, row: int, col: int) -> None:
        entries = self.cell_entries_map.get((row, col), [])
        if not entries:
            return
        if len(entries) == 1:
            entry = entries[0]
        else:
            labels = [
                f"{e.entry_id} — {e.course_code} ({e.section_id}) | Room {e.room_number} | {e.instructor_id}"
                for e in entries
            ]
            choice, ok = QInputDialog.getItem(self, "Select Class to Edit", "Multiple classes share this slot:", labels, 0, False)
            if not ok:
                return
            entry = entries[labels.index(choice)]

        dlg = EditEntryDialog(self, entry, self._get_context())
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        new_slot_id, new_room, new_instructor = dlg.get_values()
        result = self.scheduler.apply_edit(self.timetable, entry.entry_id, new_slot_id, new_room, new_instructor)
        self._refresh_status_and_conflicts()
        self._refresh_timetable_grid()
        if result.is_valid:
            QMessageBox.information(self, "Edit Applied", f"Updated {entry.course_code} ({entry.section_id}) successfully.")
        else:
            details = "\n".join(f"• [{c.constraint_type}] {c.message}" for c in result.conflicts)
            QMessageBox.warning(
                self,
                "Edit Rejected — Conflict Detected",
                f"The proposed change was rejected to keep the timetable valid:\n\n{details}",
            )

    def on_load_dataset(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self, "Load Dataset JSON", str(writable_data_dir()), "JSON Files (*.json)"
        )
        if filename:
            self._load_dataset_from_path(Path(filename), show_message=True)

    def on_save_dataset(self) -> None:
        default_path = self.current_dataset_path or (writable_data_dir() / "sample_data.json")
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Dataset JSON", str(default_path), "JSON Files (*.json)"
        )
        if not filename:
            return
        try:
            DataManager.save_dataset(filename, {
                "working_days": self.working_days,
                "time_slots": self.time_slots,
                "sections": self.sections,
                "classrooms": self.classrooms,
                "instructors": self.instructors,
                "courses": self.courses,
            })
            self.current_dataset_path = Path(filename)
            QMessageBox.information(self, "Dataset Saved", f"Saved dataset to:\n{filename}")
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", str(exc))

    def on_save_timetable_json(self) -> None:
        if not self.timetable.entries or not self.timetable.is_valid:
            QMessageBox.warning(self, "Save Blocked", "Only a valid, conflict-free timetable can be saved.")
            return
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Timetable JSON", str(writable_data_dir() / "timetable.json"), "JSON Files (*.json)"
        )
        if not filename:
            return
        try:
            DataManager.save_timetable(filename, self.timetable)
            QMessageBox.information(self, "Timetable Saved", f"Saved approved timetable to:\n{filename}")
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", str(exc))

    def on_export_csv(self) -> None:
        if not self.timetable.entries or not self.timetable.is_valid:
            QMessageBox.warning(self, "Export Blocked", "Only a valid, conflict-free timetable can be exported to CSV.")
            return
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Timetable CSV", str(writable_data_dir() / "timetable.csv"), "CSV Files (*.csv)"
        )
        if not filename:
            return
        try:
            DataManager.export_csv(filename, self.timetable, self._get_context())
            QMessageBox.information(self, "CSV Exported", f"Exported timetable CSV to:\n{filename}")
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", str(exc))

    def on_export_pdf(self) -> None:
        if not self.timetable.entries or not self.timetable.is_valid:
            QMessageBox.warning(self, "Export Blocked", "Only a valid, conflict-free timetable can be exported to PDF.")
            return
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Timetable PDF", str(writable_data_dir() / "timetable.pdf"), "PDF Files (*.pdf)"
        )
        if not filename:
            return
        try:
            DataManager.export_pdf(filename, self.timetable, self._get_context(), logo_path=self.logo_path)
            QMessageBox.information(self, "PDF Exported", f"Exported timetable PDF to:\n{filename}")
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", str(exc))

    # ------------------------------------------------------------------
    # CRUD: Courses (FR-01)
    # ------------------------------------------------------------------

    def on_add_course(self) -> None:
        if not self.instructors or not self.sections:
            QMessageBox.warning(self, "Missing Data", "Add at least one instructor and student section first.")
            return
        dlg = CourseDialog(self, self.instructors, self.sections)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            course = dlg.get_course()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Course", str(exc))
            return
        if any(c.offering_key == course.offering_key for c in self.courses):
            QMessageBox.warning(self, "Duplicate", f"Course '{course.course_code}' for section '{course.section_id}' already exists.")
            return
        self.courses.append(course)
        ins = self.instructors.get(course.instructor_id)
        if ins and course.course_code not in ins.assigned_courses:
            ins.assigned_courses.append(course.course_code)
        self._sync_scheduler_and_revalidate()

    def on_edit_course(self) -> None:
        row = self.courses_table.currentRow()
        if row < 0 or row >= len(self.courses):
            QMessageBox.information(self, "Edit Course", "Select a course row first.")
            return
        existing = self.courses[row]
        dlg = CourseDialog(self, self.instructors, self.sections, existing)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            updated = dlg.get_course()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Course", str(exc))
            return
        if any(i != row and c.offering_key == updated.offering_key for i, c in enumerate(self.courses)):
            QMessageBox.warning(self, "Duplicate", f"Another offering for '{updated.course_code}' ({updated.section_id}) already exists.")
            return
        self.courses[row] = updated
        ins = self.instructors.get(updated.instructor_id)
        if ins and updated.course_code not in ins.assigned_courses:
            ins.assigned_courses.append(updated.course_code)
        self._sync_scheduler_and_revalidate()

    def on_delete_course(self) -> None:
        row = self.courses_table.currentRow()
        if row < 0 or row >= len(self.courses):
            QMessageBox.information(self, "Delete Course", "Select a course row first.")
            return
        course = self.courses[row]
        reply = QMessageBox.question(
            self, "Confirm Delete", f"Remove course '{course.course_code}' ({course.section_id})?"
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        del self.courses[row]
        self.timetable.entries = [
            e for e in self.timetable.entries if not (e.course_code == course.course_code and e.section_id == course.section_id)
        ]
        self._sync_scheduler_and_revalidate()

    # ------------------------------------------------------------------
    # CRUD: Instructors (FR-02)
    # ------------------------------------------------------------------

    def _selected_instructor_id(self) -> Optional[str]:
        row = self.instructors_table.currentRow()
        if row < 0:
            return None
        item = self.instructors_table.item(row, 0)
        return item.text() if item else None

    def on_add_instructor(self) -> None:
        dlg = InstructorDialog(self, self.working_days, self.time_slots)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            ins = dlg.get_instructor()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Instructor", str(exc))
            return
        if ins.instructor_id in self.instructors:
            QMessageBox.warning(self, "Duplicate", f"Instructor ID '{ins.instructor_id}' already exists.")
            return
        self.instructors[ins.instructor_id] = ins
        self._sync_scheduler_and_revalidate()

    def on_edit_instructor(self) -> None:
        iid = self._selected_instructor_id()
        if not iid or iid not in self.instructors:
            QMessageBox.information(self, "Edit Instructor", "Select an instructor row first.")
            return
        dlg = InstructorDialog(self, self.working_days, self.time_slots, self.instructors[iid])
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            updated = dlg.get_instructor()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Instructor", str(exc))
            return
        self.instructors[iid] = updated
        self._sync_scheduler_and_revalidate()

    def on_delete_instructor(self) -> None:
        iid = self._selected_instructor_id()
        if not iid or iid not in self.instructors:
            QMessageBox.information(self, "Delete Instructor", "Select an instructor row first.")
            return
        if any(c.instructor_id == iid for c in self.courses):
            QMessageBox.warning(self, "In Use", f"Instructor '{iid}' is assigned to one or more courses. Reassign them first.")
            return
        if QMessageBox.question(self, "Confirm Delete", f"Remove instructor '{self.instructors[iid].name}'?") != QMessageBox.StandardButton.Yes:
            return
        del self.instructors[iid]
        self._sync_scheduler_and_revalidate()

    # ------------------------------------------------------------------
    # CRUD: Classrooms (FR-03)
    # ------------------------------------------------------------------

    def _selected_room_number(self) -> Optional[str]:
        row = self.rooms_table.currentRow()
        if row < 0:
            return None
        item = self.rooms_table.item(row, 0)
        return item.text() if item else None

    def on_add_classroom(self) -> None:
        dlg = ClassroomDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            room = dlg.get_classroom()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Classroom", str(exc))
            return
        if room.room_number in self.classrooms:
            QMessageBox.warning(self, "Duplicate", f"Classroom '{room.room_number}' already exists.")
            return
        self.classrooms[room.room_number] = room
        self._sync_scheduler_and_revalidate()

    def on_edit_classroom(self) -> None:
        rnum = self._selected_room_number()
        if not rnum or rnum not in self.classrooms:
            QMessageBox.information(self, "Edit Classroom", "Select a classroom row first.")
            return
        dlg = ClassroomDialog(self, self.classrooms[rnum])
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            updated = dlg.get_classroom()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Classroom", str(exc))
            return
        self.classrooms[rnum] = updated
        self._sync_scheduler_and_revalidate()

    def on_delete_classroom(self) -> None:
        rnum = self._selected_room_number()
        if not rnum or rnum not in self.classrooms:
            QMessageBox.information(self, "Delete Classroom", "Select a classroom row first.")
            return
        if QMessageBox.question(self, "Confirm Delete", f"Remove classroom '{rnum}'?") != QMessageBox.StandardButton.Yes:
            return
        del self.classrooms[rnum]
        self._sync_scheduler_and_revalidate()

    # ------------------------------------------------------------------
    # CRUD: Sections & Slots (FR-04)
    # ------------------------------------------------------------------

    def _selected_section_id(self) -> Optional[str]:
        row = self.sections_table.currentRow()
        if row < 0:
            return None
        item = self.sections_table.item(row, 0)
        return item.text() if item else None

    def on_add_section(self) -> None:
        dlg = SectionDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            sec = dlg.get_section()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Section", str(exc))
            return
        if sec.section_id in self.sections:
            QMessageBox.warning(self, "Duplicate", f"Section '{sec.section_id}' already exists.")
            return
        self.sections[sec.section_id] = sec
        self._sync_scheduler_and_revalidate()

    def on_edit_section(self) -> None:
        sid = self._selected_section_id()
        if not sid or sid not in self.sections:
            QMessageBox.information(self, "Edit Section", "Select a section row first.")
            return
        dlg = SectionDialog(self, self.sections[sid])
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            updated = dlg.get_section()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Section", str(exc))
            return
        self.sections[sid] = updated
        self._sync_scheduler_and_revalidate()

    def on_delete_section(self) -> None:
        sid = self._selected_section_id()
        if not sid or sid not in self.sections:
            QMessageBox.information(self, "Delete Section", "Select a section row first.")
            return
        if any(c.section_id == sid for c in self.courses):
            QMessageBox.warning(self, "In Use", f"Section '{sid}' is assigned to one or more courses. Remove them first.")
            return
        if QMessageBox.question(self, "Confirm Delete", f"Remove section '{sid}'?") != QMessageBox.StandardButton.Yes:
            return
        del self.sections[sid]
        self._sync_scheduler_and_revalidate()

    def on_add_working_day(self) -> None:
        day, ok = QInputDialog.getText(self, "Add Working Day", "Enter day name (e.g. Saturday):")
        if not ok or not day.strip():
            return
        cleaned = day.strip().title()
        if any(d.lower() == cleaned.lower() for d in self.working_days):
            QMessageBox.information(self, "Exists", f"'{cleaned}' is already a working day.")
            return
        self.working_days.append(cleaned)
        self._sync_scheduler_and_revalidate()

    def _selected_slot_id(self) -> Optional[str]:
        row = self.slots_table.currentRow()
        if row < 0:
            return None
        item = self.slots_table.item(row, 0)
        return item.text() if item else None

    def on_add_slot(self) -> None:
        if not self.working_days:
            QMessageBox.warning(self, "Missing Days", "Add a working day first.")
            return
        dlg = TimeSlotDialog(self, self.working_days)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            slot = dlg.get_slot()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Time Slot", str(exc))
            return
        if slot.slot_id in self.time_slots:
            QMessageBox.warning(self, "Duplicate", f"Slot ID '{slot.slot_id}' already exists.")
            return
        self.time_slots[slot.slot_id] = slot
        self._sync_scheduler_and_revalidate()

    def on_edit_slot(self) -> None:
        sid = self._selected_slot_id()
        if not sid or sid not in self.time_slots:
            QMessageBox.information(self, "Edit Time Slot", "Select a time slot row first.")
            return
        dlg = TimeSlotDialog(self, self.working_days, self.time_slots[sid])
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            updated = dlg.get_slot()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Time Slot", str(exc))
            return
        self.time_slots[sid] = updated
        self._sync_scheduler_and_revalidate()

    def on_delete_slot(self) -> None:
        sid = self._selected_slot_id()
        if not sid or sid not in self.time_slots:
            QMessageBox.information(self, "Delete Time Slot", "Select a time slot row first.")
            return
        if QMessageBox.question(self, "Confirm Delete", f"Remove time slot '{sid}'?") != QMessageBox.StandardButton.Yes:
            return
        del self.time_slots[sid]
        for ins in self.instructors.values():
            if sid in ins.available_slots:
                ins.available_slots.remove(sid)
        self._sync_scheduler_and_revalidate()

    # ------------------------------------------------------------------
    # AI Assistant (Section 6)
    # ------------------------------------------------------------------

    def on_ai_generate_proposal(self) -> None:
        prompt = self.ai_prompt_edit.toPlainText().strip()
        assistant = AIAssistant(
            provider=str(self.ai_provider_combo.currentData()),
            api_key=self.ai_key_edit.text().strip(),
            model=self.ai_model_edit.text().strip(),
            base_url=self.ai_base_url_edit.text().strip(),
        )
        proposal = assistant.propose_change(prompt, self.timetable, self._get_context(), self.validator)
        self.current_proposal = proposal

        lines = [
            f"Source: {proposal.source.upper()}",
            f"Action: {proposal.action}",
            f"Summary: {proposal.summary}",
            f"Explanation: {proposal.explanation}",
            "",
        ]
        if proposal.original_entry:
            orig = proposal.original_entry
            old_slot = self.time_slots.get(orig.slot_id)
            old_slot_lbl = f"{old_slot.day} {old_slot.time_label} ({old_slot.slot_id})" if old_slot else orig.slot_id
            lines.append("BEFORE:")
            lines.append(
                f"  Entry {orig.entry_id} | {orig.course_code} ({orig.section_id}) | "
                f"Slot: {old_slot_lbl} | Room: {orig.room_number} | Instructor: {orig.instructor_id}"
            )
            new_sid = proposal.proposed_slot_id or orig.slot_id
            new_slot = self.time_slots.get(new_sid)
            new_slot_lbl = f"{new_slot.day} {new_slot.time_label} ({new_slot.slot_id})" if new_slot else new_sid
            new_room = proposal.proposed_room_number or orig.room_number
            new_ins = proposal.proposed_instructor_id or orig.instructor_id
            lines.append("AFTER (Proposed):")
            lines.append(
                f"  Entry {orig.entry_id} | {orig.course_code} ({orig.section_id}) | "
                f"Slot: {new_slot_lbl} | Room: {new_room} | Instructor: {new_ins}"
            )
            lines.append("")

        if proposal.is_valid:
            self.ai_status_label.setText("VALID PROPOSAL — Ready for Your Confirmation (0 conflicts)")
            self.ai_status_label.setStyleSheet("font-weight: 700; color: #166534;")
            lines.append("VALIDATOR RESULT: PASSED (0 scheduling conflicts).")
            self.btn_ai_confirm.setEnabled(True)
        else:
            self.ai_status_label.setText(f"BLOCKED BY VALIDATOR — {len(proposal.conflicts)} issue(s)")
            self.ai_status_label.setStyleSheet("font-weight: 700; color: #991B1B;")
            lines.append("VALIDATOR RESULT: REJECTED")
            for c in proposal.conflicts:
                lines.append(f"  • [{c.constraint_type}] {c.message}")
            self.btn_ai_confirm.setEnabled(False)

        self.btn_ai_discard.setEnabled(True)
        self.ai_detail_view.setPlainText("\n".join(lines))

    def on_ai_confirm_proposal(self) -> None:
        if not self.current_proposal or not self.current_proposal.is_valid:
            return
        assistant = AIAssistant()
        result = assistant.apply_confirmed_proposal(self.current_proposal, self.timetable, self.scheduler)
        self._refresh_status_and_conflicts()
        self._refresh_timetable_grid()

        if result.is_valid:
            summary = self.current_proposal.summary
            self.on_ai_discard_proposal()
            QMessageBox.information(self, "Proposal Applied", f"Applied AI proposal after validation:\n\n{summary}")
        else:
            details = "\n".join(f"• [{c.constraint_type}] {c.message}" for c in result.conflicts)
            QMessageBox.warning(self, "Application Blocked", f"Could not apply proposal:\n\n{details}")

    def on_ai_discard_proposal(self) -> None:
        self.current_proposal = None
        if hasattr(self, "ai_status_label"):
            self.ai_status_label.setText("No pending proposal.")
            self.ai_status_label.setStyleSheet("font-weight: 700; color: #334155;")
            self.ai_detail_view.clear()
            self.btn_ai_confirm.setEnabled(False)
            self.btn_ai_discard.setEnabled(False)
