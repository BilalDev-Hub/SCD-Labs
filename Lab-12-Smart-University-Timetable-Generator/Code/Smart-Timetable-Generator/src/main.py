"""Entry point for the Smart University Timetable Generator desktop application."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtWidgets import QApplication

from src.ui_main import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Smart University Timetable Generator")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
