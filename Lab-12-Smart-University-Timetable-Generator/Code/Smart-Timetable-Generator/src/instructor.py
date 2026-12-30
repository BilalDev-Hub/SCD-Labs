"""Instructor domain model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Instructor:
    """Represents a faculty instructor and their scheduling availability."""

    instructor_id: str
    name: str
    assigned_courses: list[str] = field(default_factory=list)
    available_slots: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.instructor_id = self.instructor_id.strip()
        self.name = self.name.strip()
        if not self.instructor_id:
            raise ValueError("Instructor ID must not be empty.")
        if not self.name:
            raise ValueError("Instructor name must not be empty.")
        # Preserve order while deduplicating
        self.assigned_courses = list(dict.fromkeys(str(c).strip() for c in self.assigned_courses if str(c).strip()))
        self.available_slots = list(dict.fromkeys(str(s).strip() for s in self.available_slots if str(s).strip()))

    def is_available(self, slot_id: str) -> bool:
        """Return True if the instructor is available during the given slot ID."""
        return slot_id.strip() in self.available_slots

    def to_dict(self) -> dict[str, Any]:
        return {
            "instructor_id": self.instructor_id,
            "name": self.name,
            "assigned_courses": list(self.assigned_courses),
            "available_slots": list(self.available_slots),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Instructor":
        return cls(
            instructor_id=str(data["instructor_id"]),
            name=str(data["name"]),
            assigned_courses=list(data.get("assigned_courses", [])),
            available_slots=list(data.get("available_slots", [])),
        )
