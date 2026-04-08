# Data Pipeline Package

This Python package provides a modular, production-ready data pipeline framework with the following stages:
- **Ingestion**: Load data from CSV, JSON, APIs, or databases
- **Cleaning**: Handle nulls, duplicates, and data type coercion
- **Transformation**: Apply filters, aggregations, and feature engineering
- **Validation**: Validate row counts, null constraints, uniqueness, and ranges
- **Loading**: Export to CSV, Parquet, databases, or Power BI intermediates

The framework uses a DAG-based execution model with dependency resolution, parallel processing, checkpointing for resumability, and retry policies with exponential backoff.

## Features

- **Modular Architecture**: Split into core modules (`pipeline_builder`, `pipeline_executor`, `pipeline_config`, `pipeline_runner`) for better maintainability
- **Type Hints and Docstrings**: Full PEP8 compliance with comprehensive documentation
- **Absolute Imports**: Clean import structure throughout the package
- **Backward Compatibility**: Maintains existing functionality while improving structure
- **Extensible**: Easy to add custom modules by inheriting from `PipelineModule`

## Installation

- Python 3.9+
- Install dependencies: `pip install pandas pyyaml sqlalchemy requests pytest pydantic`

Or install the package:
```
pip install -e .
```

## Package Structure

```
data_pipeline/
├── __init__.py
├── cli.py              # CLI entrypoint with main() function
├── main.py             # Module entrypoint
├── README.md
├── core/
│   ├── __init__.py
│   ├── module_base.py  # Base PipelineModule class
│   ├── pipeline_builder.py  # Constructs orchestrator from config
│   ├── pipeline_config.py   # Configuration loading wrapper
│   ├── pipeline_executor.py # Execution and scheduling logic
│   └── pipeline_runner.py   # High-level runner functions
├── ingestion/          # Data ingestion modules
├── cleaning/           # Data cleaning modules
├── transformation/     # Data transformation modules
├── validation/         # Data validation modules
├── loading/            # Data loading modules
├── utils/              # Utility functions
├── config/             # Configuration management
├── tests/              # Test suite
├── examples/           # Example configurations
└── data/               # Sample data files
```

## Usage

1. Create a YAML/JSON config file (see `examples/sample_config.yaml`).

2. Run pipeline once:
```
python -m data_pipeline.main --config examples/sample_config.yaml
```

3. Resume from the last checkpoint:
```
python -m data_pipeline.main --config examples/sample_config.yaml --resume
```

4. Schedule execution every hour:
```
python -m data_pipeline.main --config examples/sample_config.yaml --schedule 3600
```

## DAG Configuration

Modules execute according to their `depends_on` relationships. Independent nodes run in parallel, with circular dependency detection before runtime.

Example DAG config snippet:

```yaml
pipeline:
  name: sample-data-pipeline
  env: dev
  checkpoint_path: .pipeline/checkpoint.db
  parallel_workers: 4
  logging:
    level: INFO
    path: logs/pipeline.log
    json_output: true

modules:
  - name: ingest_csv
    type: CSVIngestor
    depends_on: []
    config:
      path: data/sample_input.csv
      chunksize: 10000
    retry:
      max_attempts: 3
      initial_backoff_seconds: 1.0
      max_backoff_seconds: 8.0

  - name: clean_data
    type: CleaningModule
    depends_on:
      - ingest_csv
    config:
      rules:
        drop_nulls: true
        drop_nulls_columns: ["customer_id", "order_value"]
        drop_duplicates: true
        drop_duplicates_columns: ["customer_id", "order_id"]

  - name: load_output
    type: LoadingModule
    depends_on:
      - clean_data
    config:
      output:
        csv: output/cleaned_data.csv
```

## Extensibility

Create custom modules by inheriting from `data_pipeline.core.module_base.PipelineModule` and registering them in the `MODULE_REGISTRY` in `pipeline_builder.py`.

## Testing

Run the test suite:
```
pytest -q data_pipeline/tests

