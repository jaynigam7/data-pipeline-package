"""
Data Pipeline - Automated ETL Framework

A modular, production-ready data pipeline library supporting:
- DAG-based execution
- Module validation, retry, and checkpointing
- Config-driven pipelines with env overrides
- Structured JSON logging
"""

__version__ = "0.1.0"
__author__ = "Data Pipeline Contributors"
__license__ = "MIT"

from data_pipeline.config.config import load_config
from data_pipeline.core.orchestrator import PipelineOrchestrator
from data_pipeline.core.module_base import PipelineModule
from data_pipeline.state.checkpoint import CheckpointStore

__all__ = [
    "PipelineOrchestrator",
    "PipelineModule",
    "CheckpointStore",
    "load_config",
]

