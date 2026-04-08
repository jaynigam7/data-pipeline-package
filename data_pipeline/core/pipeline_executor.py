from __future__ import annotations

import time
from typing import Any, Dict

from data_pipeline.core.orchestrator import PipelineOrchestrator
from data_pipeline.utils.logger import get_logger


class PipelineExecutor:
    def __init__(self, orchestrator: PipelineOrchestrator):
        self.orchestrator = orchestrator
        self.logger = get_logger("PipelineExecutor")

    def execute(self, resume: bool = False) -> Dict[str, Any]:
        """Execute the pipeline once and return module outputs."""
        return self.orchestrator.run(resume=resume)

    def schedule(self, interval_seconds: int, resume: bool = False) -> None:
        """Run the pipeline on a fixed interval, logging failures and continuing."""
        self.logger.info(f"Starting scheduled pipeline every {interval_seconds} seconds")
        while True:
            try:
                self.execute(resume=resume)
            except Exception as exc:
                self.logger.error(f"Scheduled pipeline error: {exc}")
            time.sleep(interval_seconds)
