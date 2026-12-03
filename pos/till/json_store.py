import json
from pathlib import Path
from typing import Any


def save_json(file_path: str, data: Any) -> None:
    """Safely write JSON data using a with context manager."""
    path=Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data,f, indent=2, default=str)


def load_json(file_path: str, default: Any=None) -> Any:
    """Safely read JSON data using a with context manager."""
    path=Path(file_path)
    if not path.exists():
        return [] if default is None else default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)