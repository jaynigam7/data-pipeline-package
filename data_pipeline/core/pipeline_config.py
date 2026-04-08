from __future__ import annotations

from typing import Optional

from data_pipeline.config.config import load_config
from data_pipeline.config.schema import PipelineConfig


def load_pipeline_config(config_path: str, env: Optional[str] = None) -> PipelineConfig:
    """Load and validate pipeline configuration from a YAML or JSON file."""
    return load_config(config_path, env=env)
