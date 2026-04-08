import argparse
from typing import Optional

from data_pipeline.core.pipeline_builder import build_pipeline as build_pipeline_from_config
from data_pipeline.core.pipeline_runner import run_pipeline, schedule_pipeline


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Data Pipeline CLI")
    parser.add_argument("--config", "-c", required=True, help="Path to config YAML/JSON")
    parser.add_argument("--env", required=False, help="Pipeline environment override")
    parser.add_argument("--resume", action="store_true", help="Resume from the last checkpoint")
    parser.add_argument("--schedule", type=int, default=0, help="Schedule interval in seconds (0 = no schedule)")
    args = parser.parse_args(argv)

    if args.schedule > 0:
        return schedule_pipeline(args.config, args.schedule, env=args.env, resume=args.resume)

    return run_pipeline(args.config, env=args.env, resume=args.resume)


if __name__ == "__main__":
    raise SystemExit(main())
