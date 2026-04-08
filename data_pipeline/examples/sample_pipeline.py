from pathlib import Path

from data_pipeline.cli import build_pipeline_from_config


def run_sample_pipeline() -> None:
    config_path = Path(__file__).parent / "sample_config.yaml"
    orchestrator = build_pipeline_from_config(str(config_path))
    results = orchestrator.run()
    print(f"Completed sample pipeline with modules: {list(results)}")


if __name__ == "__main__":
    run_sample_pipeline()
