
import json
import pytest

from contractguard.parser.exporter import export_json


def test_export_json(tmp_path):
    report = {"summary": {"total_endpoints": 5}}

    output = tmp_path / "report.json"
    export_json(report, str(output))

    assert output.exists()

    with output.open(encoding="utf-8") as file:
        data = json.load(file)

    assert data == report


def test_export_creates_parent_directories(tmp_path):
    report = {"summary": {"total_endpoints": 3}}

    output = tmp_path / "reports" / "nested" / "report.json"
    export_json(report, str(output))

    assert output.exists()


def test_export_preserves_unicode(tmp_path):
    report = {"description": "API மாற்றங்கள்"}

    output = tmp_path / "report.json"
    export_json(report, str(output))

    content = output.read_text(encoding="utf-8")

    assert "API மாற்றங்கள்" in content


def test_export_overwrites_existing_file(tmp_path):
    output = tmp_path / "report.json"
    output.write_text('{"old": true}', encoding="utf-8")

    export_json({"new": True}, str(output))

    with output.open(encoding="utf-8") as file:
        assert json.load(file) == {"new": True}


def test_export_invalid_path():
    with pytest.raises((OSError, ValueError)):
        export_json({"test": True}, "\0invalid.json")
