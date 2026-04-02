import argparse
import time
from pathlib import Path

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
from data_pipeline.utils.logger import get_logger


def build_pipeline_from_config(config_path: str) -> PipelineOrchestrator:
    config = load_config(config_path)
    orchestrator = PipelineOrchestrator(config)

    ingestion_cfg = config.get("ingestion", {})
    ingestion_type = ingestion_cfg.get("type", "csv").lower()

    if ingestion_type == "csv":
        orchestrator.add_module(CSVIngestor(ingestion_cfg))
    elif ingestion_type == "json":
        orchestrator.add_module(JSONIngestor(ingestion_cfg))
    elif ingestion_type == "api":
        orchestrator.add_module(APIIngestor(ingestion_cfg))
    elif ingestion_type in ["db", "database"]:
        orchestrator.add_module(DBIngestor(ingestion_cfg))
    else:
        raise ValueError(f"Unsupported ingestion type: {ingestion_type}")

    orchestrator.add_module(CleaningModule(config.get("cleaning", {})))
    orchestrator.add_module(TransformationModule(config.get("transformation", {})))
    orchestrator.add_module(ValidationModule(config.get("validation", {})))
    orchestrator.add_module(LoadingModule(config.get("loading", {})))
    return orchestrator


def schedule_pipeline(orchestrator: PipelineOrchestrator, interval_seconds: int):
    logger = get_logger("Scheduler")
    logger.info(f"Starting scheduler interval {interval_seconds} seconds")
    while True:
        try:
            orchestrator.run()
        except Exception as e:
            logger.error(f"Scheduled pipeline error: {e}")
        time.sleep(interval_seconds)


def main():
    parser = argparse.ArgumentParser(description="Data Pipeline CLI")
    parser.add_argument("--config", required=True, help="Path to config YAML/JSON")
    parser.add_argument("--schedule", type=int, default=0, help="Schedule interval in seconds (0 no schedule)")
    args = parser.parse_args()

    orchestrator = build_pipeline_from_config(args.config)

    if args.schedule > 0:
        schedule_pipeline(orchestrator, args.schedule)
    else:
        orchestrator.run()


if __name__ == "__main__":
    main()
