"""Activity logger lokal (file teks, tanpa data kredensial)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path


class ActivityLogger:
    def __init__(self, log_file: str | Path | None = None):
        self.entries: list[str] = []
        self.log_file = Path(log_file) if log_file else None

    def log(self, message: str) -> str:
        line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
        self.entries.append(line)
        if self.log_file:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_file, "a", encoding="utf-8") as handle:
                handle.write(line + "\n")
        return line

    def text(self) -> str:
        return "\n".join(self.entries)
