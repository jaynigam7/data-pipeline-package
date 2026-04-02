# Data Pipeline Library

This Python library provides a modular data pipeline framework with following stages:
- ingestion (CSV/JSON/API/DB)
- cleaning (nulls, duplicates, dtype coercion)
- transformation (filter, aggregation, features)
- validation (row count, not_null, unique, range)
- loading (csv/parquet/database/Power BI intermediate)

## Installation

- Python 3.9+
- `pip install pandas pyyaml sqlalchemy requests pytest`

## Usage

1. Create a YAML/JSON config (see `config/sample_config.yaml`).
2. Run pipeline:

```
python -m data_pipeline.cli --config f:\python\data_pipeline\config\sample_config.yaml
```

3. Schedule:

```
python -m data_pipeline.cli --config f:\python\data_pipeline\config\sample_config.yaml --schedule 3600
```

## Extensibility

Implement a custom module inheriting from `data_pipeline.core.module_base.PipelineModule` and call `orchestrator.add_module(custom_module)`.

## Test

```
pytest -q f:\python\data_pipeline\tests
```
