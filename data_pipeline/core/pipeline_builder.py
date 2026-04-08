from __future__ import annotations

from typing import Dict, Optional, Type

from data_pipeline.config.schema import PipelineConfig
from data_pipeline.core.orchestrator import PipelineOrchestrator
from data_pipeline.core.pipeline_config import load_pipeline_config
from data_pipeline.ingestion.api_ingestor import APIIngestor
from data_pipeline.ingestion.csv_ingestor import CSVIngestor
from data_pipeline.ingestion.db_ingestor import DBIngestor
from data_pipeline.ingestion.json_ingestor import JSONIngestor
from data_pipeline.loading.loader import LoadingModule
from data_pipeline.cleaning.cleaning import CleaningModule
from data_pipeline.transformation.transformation import TransformationModule
from data_pipeline.validation.validation import ValidationModule

MODULE_REGISTRY: Dict[str, Type] = {
    "CSVIngestor": CSVIngestor,
    "JSONIngestor": JSONIngestor,
    "APIIngestor": APIIngestor,
    "DBIngestor": DBIngestor,
    "CleaningModule": CleaningModule,
    "TransformationModule": TransformationModule,
    "ValidationModule": ValidationModule,
    "LoadingModule": LoadingModule,
}


def build_pipeline(config_path: str, env: Optional[str] = None) -> PipelineOrchestrator:
    """Build a pipeline orchestrator from a validated configuration."""
    config: PipelineConfig = load_pipeline_config(config_path, env=env)
    orchestrator = PipelineOrchestrator(config)

    for module_spec in config.modules:
        if not module_spec.enabled:
            continue

        module_cls = MODULE_REGISTRY.get(module_spec.type)
        if module_cls is None:
            raise ValueError(f"Unsupported module type: {module_spec.type}")

        orchestrator.add_module(
            module_cls(
                config={**module_spec.config, "retry": module_spec.retry.model_dump()},
                name=module_spec.name,
                depends_on=module_spec.depends_on or None,
                retry_config=module_spec.retry,
            )
        )

    return orchestrator
