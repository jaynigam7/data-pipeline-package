from typing import Any, Dict
import pandas as pd

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.schema import DataSchema


class ValidationModule(PipelineModule):
    input_schema = DataSchema(name="ValidationInput", payload_type="any", version="1.0")
    output_schema = DataSchema(name="ValidationOutput", payload_type="any", version="1.0")

    def run(self, data: Any = None) -> Any:
        if data is None:
            raise ValueError("ValidationModule requires input data")

        rules = self.config.get("rules", {})
        self.errors = []

        if hasattr(data, "shape") and isinstance(data, pd.DataFrame):
            if rules.get("row_count_min") is not None:
                if len(data) < rules.get("row_count_min"):
                    self.errors.append("row_count_min")

            if rules.get("not_null"):
                for col in rules.get("not_null", []):
                    if col in data.columns and data[col].isnull().any():
                        self.errors.append(f"not_null_{col}")

            if rules.get("unique"):
                for col in rules.get("unique", []):
                    if col in data.columns and data[col].duplicated().any():
                        self.errors.append(f"unique_{col}")

            if rules.get("value_range"):
                for col, bounds in rules.get("value_range", {}).items():
                    if col in data.columns:
                        minv, maxv = bounds.get("min"), bounds.get("max")
                        if minv is not None and (data[col] < minv).any():
                            self.errors.append(f"{col}_min")
                        if maxv is not None and (data[col] > maxv).any():
                            self.errors.append(f"{col}_max")

        self.log(f"Validation errors: {self.errors}")

        if self.errors:
            raise ValueError(f"Validation failed: {self.errors}")

        return data
