from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from pydantic import BaseModel, Field, field_validator


class DataSchema(BaseModel):
    name: str = Field(default="any")
    payload_type: str = Field(default="any")
    version: str = Field(default="1.0")
    required_fields: List[str] = Field(default_factory=list)
    allow_none: bool = Field(default=False)

    @field_validator("payload_type")
    def payload_type_allowed(cls, value: str) -> str:
        allowed = {"any", "dataframe", "generator", "dict", "list", "str"}
        if value not in allowed:
            raise ValueError(f"Unsupported payload_type: {value}")
        return value

    def validate_payload(self, payload: Any) -> Any:
        if payload is None:
            if self.allow_none:
                return payload
            raise ValueError(f"Payload for {self.name} cannot be None")

        if self.payload_type == "dataframe":
            if not hasattr(payload, "shape"):
                raise ValueError(f"Payload for {self.name} must be a pandas DataFrame")

        elif self.payload_type == "generator":
            if not hasattr(payload, "__iter__"):
                raise ValueError(f"Payload for {self.name} must be an iterable or generator")

        elif self.payload_type == "dict":
            if not isinstance(payload, dict):
                raise ValueError(f"Payload for {self.name} must be a dict")

        elif self.payload_type == "list":
            if not isinstance(payload, list):
                raise ValueError(f"Payload for {self.name} must be a list")

        elif self.payload_type == "str":
            if not isinstance(payload, str):
                raise ValueError(f"Payload for {self.name} must be a string")

        return payload

    def is_compatible_with(self, other: DataSchema) -> bool:
        if self.payload_type != "any" and other.payload_type != "any":
            if self.payload_type != other.payload_type:
                return False

        if other.required_fields and self.required_fields:
            return set(other.required_fields).issubset(set(self.required_fields))

        return True


class ModuleRetryConfig(BaseModel):
    max_attempts: int = Field(default=1, ge=1)
    initial_backoff_seconds: float = Field(default=1.0, ge=0.0)
    max_backoff_seconds: float = Field(default=30.0, ge=0.0)
    jitter: bool = Field(default=False)

    def backoff_delay(self, attempt: int) -> float:
        delay = min(self.initial_backoff_seconds * (2 ** (attempt - 1)), self.max_backoff_seconds)
        if self.jitter:
            from random import uniform

            delay = delay * uniform(0.75, 1.25)
        return delay
