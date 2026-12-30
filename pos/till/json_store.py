import json
from pathlib import Path


def save_json(file_path, data):

    path=Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)  # make folder if not there
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)  # default=str converts dates to text so json doesnt break


def load_json(file_path):
    # if file doesnt exist yet jsut return empty list
    path=Path(file_path)
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(json.load(f))  # read json text back as list
