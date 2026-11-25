"""Persistent application settings."""

from pathlib import Path
import json


class Settings:
    """Load, update, and save application settings."""

    def __init__(self) -> None:
        """Initialize the settings path and default values."""
        self.path = Path.home() / ".config" / "x-transcriber-ui" / "settings.json"
        self.data = {
            "language": "es",
            "model": "base",
            "output_dir": "",
            "recent_files": [],
        }
        self.load()

    def load(self) -> None:
        """Load settings from disk when a valid JSON file exists."""
        if self.path.exists():
            try:
                stored = json.loads(self.path.read_text(encoding="utf-8"))
                self.data.update(stored)
            except (json.JSONDecodeError, OSError):
                pass

    def save(self) -> None:
        """Persist the current settings to disk."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def __getitem__(self, key: str):
        return self.data[key]

    def __setitem__(self, key: str, value) -> None:
        self.data[key] = value
        self.save()
