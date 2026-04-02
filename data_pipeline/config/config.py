import json
from pathlib import Path
from typing import Dict, Any

import yaml


def load_config(path: str) -> Dict[str, Any]:
    full_path = Path(path)
    if not full_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    if full_path.suffix.lower() in [".yaml", ".yml"]:
        with open(full_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    elif full_path.suffix.lower() == ".json":
        with open(full_path, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        raise ValueError("Unsupported config format. Use JSON or YAML")
