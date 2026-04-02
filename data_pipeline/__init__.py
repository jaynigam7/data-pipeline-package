"""
Data Pipeline - Automated ETL Framework

A modular, production-ready data pipeline library supporting:
- Multiple ingestion sources (CSV, JSON, API, Database)
- Data cleaning and validation
- Transformation and feature engineering
- Multiple output formats (CSV, Parquet, Database)
"""

__version__ = "0.1.0"
__author__ = "Data Pipeline Contributors"
__license__ = "MIT"

from data_pipeline.core.orchestrator import PipelineOrchestrator
from data_pipeline.config.config import load_config
from data_pipeline.ingestion.csv_ingestor import CSVIngestor
from data_pipeline.ingestion.json_ingestor import JSONIngestor
from data_pipeline.cleaning.cleaning import CleaningModule
from data_pipeline.transformation.transformation import TransformationModule
from data_pipeline.validation.validation import ValidationModule
from data_pipeline.loading.loader import LoadingModule

__all__ = [
    "PipelineOrchestrator",
    "load_config",
    "CSVIngestor",
    "JSONIngestor",
    "CleaningModule",
    "TransformationModule",
    "ValidationModule",
    "LoadingModule",
]

