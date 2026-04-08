from __future__ import annotations

import json
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from pydantic import ValidationError

from data_pipeline.core.schema import DataSchema, ModuleRetryConfig
from data_pipeline.state.checkpoint import CheckpointStore
from data_pipeline.utils.logger import get_logger


class PipelineModule(ABC):
    input_schema: Optional[DataSchema] = None
    output_schema: Optional[DataSchema] = None
    schema_version: str = "1.0"
    depends_on: Optional[List[str]] = None
    retry_config: ModuleRetryConfig = ModuleRetryConfig()

    def __init__(
        self,
        config: Dict[str, Any],
        name: Optional[str] = None,
        depends_on: Optional[List[str]] = None,
        retry_config: Optional[ModuleRetryConfig] = None,
    ):
        self.config = config or {}
        self.name = name or self.__class__.__name__
        self.depends_on = depends_on
        self.retry_config = retry_config or ModuleRetryConfig(**self.config.get("retry", {}))
        self.logger = get_logger(self.name)
        self.state: Dict[str, Any] = {}

    @abstractmethod
    def run(self, data: Any = None) -> Any:
        raise NotImplementedError

    def _prepare_input(self, upstream_results: Dict[str, Any]) -> Any:
        if not upstream_results:
            return None
        if len(upstream_results) == 1:
            return next(iter(upstream_results.values()))
        return upstream_results

    def validate_input(self, data: Any = None) -> Any:
        if self.input_schema is not None:
            return self.input_schema.validate_payload(data)
        return data

    def validate_output(self, data: Any = None) -> Any:
        if self.output_schema is not None:
            return self.output_schema.validate_payload(data)
        return data

    def log(self, message: str, level: str = "info") -> None:
        logger_method = getattr(self.logger, level, self.logger.info)
        logger_method(message)

    def handle_failure(self, exc: Exception) -> None:
        self.log(f"Error in module {self.name}: {exc}", level="error")
        raise exc

    def execute(self, upstream_results: Dict[str, Any], checkpoint: CheckpointStore) -> Any:
        request_data = self._prepare_input(upstream_results)
        validated_input = self.validate_input(request_data)
        self.state["input_sources"] = list(upstream_results.keys())

        attempt = 0
        while True:
            attempt += 1
            try:
                self.log(json.dumps({"status": "started", "attempt": attempt, "dependencies": self.state["input_sources"]}))
                start_at = time.monotonic()
                result = self.run(validated_input)
                duration = time.monotonic() - start_at
                validated_output = self.validate_output(result)
                self.state["execution_time_seconds"] = duration
                self.log(json.dumps({"status": "completed", "duration_seconds": duration, "attempt": attempt}))
                checkpoint.save_module_output(self.name, validated_output, self.output_schema)
                return validated_output
            except ValidationError as exc:
                self.log(json.dumps({"status": "validation_failed", "error": str(exc)}), level="error")
                checkpoint.record_status(self.name, "failed", message=str(exc), schema_version=self.schema_version)
                raise
            except Exception as exc:
                if attempt >= self.retry_config.max_attempts:
                    self.log(json.dumps({"status": "failed", "attempt": attempt, "error": str(exc)}), level="error")
                    checkpoint.record_status(self.name, "failed", message=str(exc), schema_version=self.schema_version)
                    raise
                delay = self.retry_config.backoff_delay(attempt)
                self.log(json.dumps({"status": "retrying", "attempt": attempt, "delay_seconds": delay, "error": str(exc)}), level="warning")
                time.sleep(delay)
