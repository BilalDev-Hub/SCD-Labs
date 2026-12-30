"""Course and student section domain models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class StudentSection:
    """Represents a student cohort/section taking a set of courses."""

    section_id: str
    name: str
    student_count: int

    def __post_init__(self) -> None:
        self.section_id = self.section_id.strip()
        self.name = self.name.strip()
        if not self.section_id:
            raise ValueError("Section ID must not be empty.")
        if not self.name:
            raise ValueError("Section name must not be empty.")
        if not isinstance(self.student_count, int) or isinstance(self.student_count, bool) or self.student_count <= 0:
            raise ValueError("Student count must be a positive integer.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "section_id": self.section_id,
            "name": self.name,
            "student_count": self.student_count,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StudentSection":
        return cls(
            section_id=str(data["section_id"]),
            name=str(data["name"]),
            student_count=int(data["student_count"]),
        )


@dataclass
class Course:
    """Represents a course offering assigned to an instructor and student section."""

    course_code: str
    title: str
    credit_hours: int
    weekly_sessions: int
    instructor_id: str
    section_id: str
    requires_lab: bool = False

    def __post_init__(self) -> None:
        self.course_code = self.course_code.strip()
        self.title = self.title.strip()
        self.instructor_id = self.instructor_id.strip()
        self.section_id = self.section_id.strip()
        if not self.course_code:
            raise ValueError("Course code must not be empty.")
        if not self.title:
            raise ValueError("Course title must not be empty.")
        if not self.instructor_id:
            raise ValueError("Assigned instructor ID must not be empty.")
        if not self.section_id:
            raise ValueError("Student section ID must not be empty.")
        if not isinstance(self.credit_hours, int) or isinstance(self.credit_hours, bool) or self.credit_hours < 1:
            raise ValueError("Credit hours must be an integer >= 1.")
        if not isinstance(self.weekly_sessions, int) or isinstance(self.weekly_sessions, bool) or self.weekly_sessions < 1:
            raise ValueError("Weekly sessions must be an integer >= 1.")
        self.requires_lab = bool(self.requires_lab)

    @property
    def offering_key(self) -> tuple[str, str]:
        """Uniquely identifies a course offering for a specific student section."""
        return (self.course_code, self.section_id)

    def to_dict(self) -> dict[str, Any]:
        return {
            "course_code": self.course_code,
            "title": self.title,
            "credit_hours": self.credit_hours,
            "weekly_sessions": self.weekly_sessions,
            "instructor_id": self.instructor_id,
            "section_id": self.section_id,
            "requires_lab": self.requires_lab,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Course":
        return cls(
            course_code=str(data["course_code"]),
            title=str(data["title"]),
            credit_hours=int(data["credit_hours"]),
            weekly_sessions=int(data["weekly_sessions"]),
            instructor_id=str(data["instructor_id"]),
            section_id=str(data["section_id"]),
            requires_lab=bool(data.get("requires_lab", False)),
        )
