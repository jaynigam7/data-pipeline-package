from __future__ import annotations

import argparse
from typing import Any, Optional

from data_pipeline.core.pipeline_builder import build_pipeline
from data_pipeline.core.pipeline_executor import PipelineExecutor
from data_pipeline.utils.logger import get_logger

logger = get_logger("PipelineRunner")


def run_pipeline(config_path: str, env: Optional[str] = None, resume: bool = False) -> int:
    """Run the pipeline using the provided configuration."""
    orchestrator = build_pipeline(config_path, env=env)
    executor = PipelineExecutor(orchestrator)
    executor.execute(resume=resume)
    return 0


def schedule_pipeline(config_path: str, interval_seconds: int, env: Optional[str] = None, resume: bool = False) -> int:
    """Schedule the pipeline to run repeatedly."""
    orchestrator = build_pipeline(config_path, env=env)
    executor = PipelineExecutor(orchestrator)
    executor.schedule(interval_seconds, resume=resume)
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Data Pipeline CLI")
    parser.add_argument("--config", "-c", required=True, help="Path to pipeline YAML or JSON configuration")
    parser.add_argument("--env", required=False, help="Environment to use from config or PIPELINE_ENV")
    parser.add_argument("--resume", action="store_true", help="Resume from the last successful checkpoint")
    parser.add_argument("--schedule", type=int, default=0, help="Schedule interval in seconds (0 = run once)")
    args = parser.parse_args(argv)

    if args.schedule > 0:
        return schedule_pipeline(args.config, args.schedule, env=args.env, resume=args.resume)

    return run_pipeline(args.config, env=args.env, resume=args.resume)
