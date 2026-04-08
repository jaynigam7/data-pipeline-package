from pathlib import Path

import pandas as pd
import pytest
import yaml

from data_pipeline.cli import build_pipeline_from_config


def test_full_pipeline_with_csv_streaming(tmp_path: Path):
    input_path = tmp_path / "input.csv"
    input_path.write_text(
        "customer_id,order_value,country\n1,10,US\n2,20,US\n3,,IN\n4,30,CA\n"
    )

    output_path = tmp_path / "output.csv"
    config_path = tmp_path / "pipeline.yaml"
    config = {
        "pipeline": {
            "name": "csv-streaming-pipeline",
            "env": "dev",
            "checkpoint_path": str(tmp_path / "checkpoint.db"),
            "parallel_workers": 2,
            "logging": {"level": "INFO", "path": str(tmp_path / "pipeline.log"), "json_output": False},
        },
        "modules": [
            {
                "name": "ingest_csv",
                "type": "CSVIngestor",
                "depends_on": [],
                "config": {"path": str(input_path), "chunksize": 2},
                "retry": {"max_attempts": 2, "initial_backoff_seconds": 0.0, "max_backoff_seconds": 0.0},
            },
            {
                "name": "clean_data",
                "type": "CleaningModule",
                "depends_on": ["ingest_csv"],
                "config": {
                    "rules": {
                        "drop_nulls": True,
                        "drop_nulls_columns": ["order_value"],
                        "drop_duplicates": True,
                        "drop_duplicates_columns": ["customer_id"],
                    }
                },
            },
            {
                "name": "transform_data",
                "type": "TransformationModule",
                "depends_on": ["clean_data"],
                "config": {"transform": {"filter": "order_value > 0"}},
            },
            {
                "name": "load_output",
                "type": "LoadingModule",
                "depends_on": ["transform_data"],
                "config": {"output": {"csv": str(output_path)}},
            },
        ],
    }

    config_path.write_text(yaml.dump(config))
    orchestrator = build_pipeline_from_config(str(config_path))

    results = orchestrator.run()
    assert "load_output" in results
    assert output_path.exists()

    output_df = pd.read_csv(output_path)
    assert output_df["order_value"].notna().all()
    assert output_df.shape[0] == 3


def test_resume_pipeline_from_checkpoint(tmp_path: Path):
    input_path = tmp_path / "input.csv"
    input_path.write_text("id,value\n1,100\n2,200\n")

    output_path = tmp_path / "resume_output.csv"
    config_path = tmp_path / "resume_pipeline.yaml"
    config = {
        "pipeline": {
            "name": "resume-pipeline",
            "env": "dev",
            "checkpoint_path": str(tmp_path / "checkpoint.db"),
            "parallel_workers": 1,
            "logging": {"level": "INFO", "path": str(tmp_path / "pipeline.log"), "json_output": False},
        },
        "modules": [
            {
                "name": "ingest_csv",
                "type": "CSVIngestor",
                "depends_on": [],
                "config": {"path": str(input_path)},
            },
            {
                "name": "load_output",
                "type": "LoadingModule",
                "depends_on": ["ingest_csv"],
                "config": {"output": {"csv": str(output_path)}},
            },
        ],
    }

    config_path.write_text(yaml.dump(config))
    orchestrator = build_pipeline_from_config(str(config_path))
    orchestrator.run()

    resumed_orchestrator = build_pipeline_from_config(str(config_path))
    results = resumed_orchestrator.run(resume=True)

    assert output_path.exists()
    assert hasattr(results["load_output"], "to_csv")
    assert results["load_output"].shape[0] == 2
