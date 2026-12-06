import json
import sys
from pathlib import Path

# Only needed if cli_data.py is NOT in the same folder as this file.
# Adjust the path to wherever cli_data.py really is.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "W3D4" / "S1-T41"))

import pytest
import cli_data


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "data.json"
    monkeypatch.setattr(cli_data, "FILE_PATH", path)
    return path


@pytest.fixture
def fake_input(monkeypatch):
    def _set(answers):
        it = iter(answers)
        monkeypatch.setattr("builtins.input", lambda _prompt="": next(it))
    return _set


def test_get_user_data_converts_types(fake_input):
    fake_input(["Asha", "30", "2500.5"])
    assert cli_data.get_user_data() == {
        "name": "Asha", "age": 30, "balance": 2500.5
    }


@pytest.mark.parametrize(
    "answers", [["A", "x", "10"], ["A", "30", "ten"], ["A", "", "10"]]
)
def test_get_user_data_bad_numbers_raise(fake_input, answers):
    fake_input(answers)
    with pytest.raises(ValueError):
        cli_data.get_user_data()


def test_save_data_writes_json(data_file, capsys):
    payload = {"name": "Asha", "age": 30, "balance": 1.5}
    cli_data.save_data(payload)
    assert json.loads(data_file.read_text(encoding="utf-8")) == payload
    assert "saved successfully" in capsys.readouterr().out


def test_read_data_missing_file(data_file, capsys):
    cli_data.read_data()
    assert "Data file not found." in capsys.readouterr().out


def test_read_data_prints_details(data_file, capsys):
    data_file.write_text(
        json.dumps({"name": "Amirtha", "age": 22, "balance": 10000.0}),
        encoding="utf-8",
    )
    cli_data.read_data()
    out = capsys.readouterr().out
    assert "Name: Amirtha" in out
    assert "Age: 22" in out
    assert "Balance: 10000.0" in out


def test_read_data_corrupt_json_raises(data_file):
    data_file.write_text("{not json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        cli_data.read_data()


def test_main_happy_path_round_trip(data_file, fake_input, capsys):
    fake_input(["Asha", "30", "99.5"])
    cli_data.main()
    out = capsys.readouterr().out
    assert "Name: Asha" in out
    assert "Program execution completed." in out
    assert json.loads(data_file.read_text())["age"] == 30


def test_main_invalid_input_message(data_file, fake_input, capsys):
    fake_input(["Asha", "abc", "1"])
    cli_data.main()
    out = capsys.readouterr().out
    assert "Invalid input" in out
    assert not data_file.exists()


def test_main_reports_file_error(tmp_path, monkeypatch, fake_input, capsys):
    monkeypatch.setattr(cli_data, "FILE_PATH", tmp_path / "no_dir" / "d.json")
    fake_input(["Asha", "30", "1"])
    cli_data.main()
    assert "File error:" in capsys.readouterr().out