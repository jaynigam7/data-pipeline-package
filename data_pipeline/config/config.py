from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import ValidationError

from data_pipeline.config.schema import PipelineConfig


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _load_raw_config(path: str) -> Dict[str, Any]:
    full_path = Path(path)
    if not full_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    if full_path.suffix.lower() in {".yaml", ".yml"}:
        with open(full_path, "r", encoding="utf-8") as file:
            return yaml.safe_load(file) or {}
    if full_path.suffix.lower() == ".json":
        with open(full_path, "r", encoding="utf-8") as file:
            return json.load(file)
    raise ValueError("Unsupported config format. Use JSON or YAML")


def load_config(path: str, env: Optional[str] = None) -> PipelineConfig:
    raw_config = _load_raw_config(path)
    environment = env or raw_config.get("pipeline", {}).get("env") or os.getenv("PIPELINE_ENV", "dev")
    overrides = raw_config.get("environments", {}).get(environment, {})
    merged_config = _deep_merge(raw_config, overrides)

    try:
        return PipelineConfig.model_validate(merged_config)
    except ValidationError as exc:
        raise ValueError(f"Config validation failed: {exc}") from exc
