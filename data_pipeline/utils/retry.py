from __future__ import annotations

from random import uniform

from pydantic import BaseModel, Field


class RetryPolicy(BaseModel):
    max_attempts: int = Field(default=1, ge=1)
    initial_backoff_seconds: float = Field(default=1.0, ge=0.0)
    max_backoff_seconds: float = Field(default=30.0, ge=0.0)
    jitter: bool = Field(default=False)

    def backoff_delay(self, attempt: int) -> float:
        base_delay = min(self.initial_backoff_seconds * (2 ** (attempt - 1)), self.max_backoff_seconds)
        if self.jitter:
            return base_delay * uniform(0.75, 1.25)
        return base_delay
