
import json
from pathlib import Path

import yaml


def load_specification(file_path: str) -> dict:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    with path.open("r", encoding="utf-8") as file:
        if extension == ".json":
            specification = json.load(file)

        elif extension in {".yaml", ".yml"}:
            specification = yaml.safe_load(file)

        else:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )

    if not isinstance(specification, dict):
        raise ValueError("API specification must be a dictionary.")

    return specification
