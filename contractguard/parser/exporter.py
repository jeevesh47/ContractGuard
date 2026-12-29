
import json
from pathlib import Path


def export_json(report: dict, output_path: str) -> None:
    """
    Export a report dictionary to a JSON file.

    Args:
        report: Generated report dictionary.
        output_path: Destination file path.
    """
    path = Path(output_path)

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)
