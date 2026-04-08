from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, Field, model_validator


class ModuleRetry(BaseModel):
    max_attempts: int = Field(default=1, ge=1)
    initial_backoff_seconds: float = Field(default=1.0, ge=0.0)
    max_backoff_seconds: float = Field(default=30.0, ge=0.0)
    jitter: bool = Field(default=False)


class ModuleSpec(BaseModel):
    name: str
    type: str
    depends_on: List[str] = Field(default_factory=list)
    config: Dict[str, Any] = Field(default_factory=dict)
    retry: ModuleRetry = Field(default_factory=ModuleRetry)
    enabled: bool = Field(default=True)
    schema_version: str = Field(default="1.0")


class LoggingConfig(BaseModel):
    level: str = Field(default="INFO")
    path: str = Field(default="pipeline.log")
    json_output: bool = Field(default=True)


class PipelineMeta(BaseModel):
    name: str = Field(default="default")
    env: str = Field(default="dev")
    checkpoint_path: str = Field(default=".pipeline/checkpoint.db")
    parallel_workers: int = Field(default=4, ge=1)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


class PipelineConfig(BaseModel):
    pipeline: PipelineMeta = Field(default_factory=PipelineMeta)
    modules: List[ModuleSpec] = Field(default_factory=list)
    environments: Dict[str, Dict[str, Any]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def unique_module_names(self):
        module_names = [module.name for module in self.modules]
        if len(module_names) != len(set(module_names)):
            raise ValueError("Module names must be unique")
        return self
