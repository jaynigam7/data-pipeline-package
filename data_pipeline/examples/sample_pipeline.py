import os

from data_pipeline.config.config import load_config
from data_pipeline.core.orchestrator import PipelineOrchestrator
from data_pipeline.ingestion.csv_ingestor import CSVIngestor
from data_pipeline.ingestion.json_ingestor import JSONIngestor
from data_pipeline.ingestion.api_ingestor import APIIngestor
from data_pipeline.ingestion.db_ingestor import DBIngestor
from data_pipeline.cleaning.cleaning import CleaningModule
from data_pipeline.transformation.transformation import TransformationModule
from data_pipeline.validation.validation import ValidationModule
from data_pipeline.loading.loader import LoadingModule


def build_pipeline(config_path):
    config = load_config(config_path)
    orchestrator = PipelineOrchestrator(config)

    ingestion_cfg = config.get("ingestion", {})
    if ingestion_cfg.get("type") == "csv":
        orchestrator.add_module(CSVIngestor(ingestion_cfg))
    elif ingestion_cfg.get("type") == "json":
        orchestrator.add_module(JSONIngestor(ingestion_cfg))
    elif ingestion_cfg.get("type") == "api":
        orchestrator.add_module(APIIngestor(ingestion_cfg))
    elif ingestion_cfg.get("type") in ["db", "database"]:
        orchestrator.add_module(DBIngestor(ingestion_cfg))
    else:
        raise ValueError("Unsupported ingestion type")

    orchestrator.add_module(CleaningModule(config.get("cleaning", {})))
    orchestrator.add_module(TransformationModule(config.get("transformation", {})))
    orchestrator.add_module(ValidationModule(config.get("validation", {})))
    orchestrator.add_module(LoadingModule(config.get("loading", {})))

    return orchestrator


if __name__ == "__main__":
    base_dir = os.path.dirname(__file__)
    config_path = os.path.join(base_dir, "../config/sample_config.yaml")

    pipeline = build_pipeline(config_path)
    pipeline.run()
