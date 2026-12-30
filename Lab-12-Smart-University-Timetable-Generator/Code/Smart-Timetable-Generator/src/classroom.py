"""Classroom domain model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

VALID_ROOM_TYPES = ("lecture", "lab")


@dataclass
class Classroom:
    """Represents a lecture room or laboratory available for scheduling."""

    room_number: str
    capacity: int
    room_type: str = "lecture"

    def __post_init__(self) -> None:
        self.room_number = self.room_number.strip()
        self.room_type = self.room_type.strip().lower()
        if not self.room_number:
            raise ValueError("Room number must not be empty.")
        if not isinstance(self.capacity, int) or isinstance(self.capacity, bool) or self.capacity <= 0:
            raise ValueError("Classroom capacity must be a positive integer.")
        if self.room_type not in VALID_ROOM_TYPES:
            raise ValueError(f"Room type must be one of {VALID_ROOM_TYPES}.")

    def is_suitable_for(self, requires_lab: bool, section_size: int) -> bool:
        """Check whether this room satisfies capacity and room-type requirements."""
        if self.capacity < section_size:
            return False
        if requires_lab and self.room_type != "lab":
            return False
        return True

    def to_dict(self) -> dict[str, Any]:
        return {
            "room_number": self.room_number,
            "capacity": self.capacity,
            "room_type": self.room_type,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Classroom":
        return cls(
            room_number=str(data["room_number"]),
            capacity=int(data["capacity"]),
            room_type=str(data.get("room_type", "lecture")),
        )
