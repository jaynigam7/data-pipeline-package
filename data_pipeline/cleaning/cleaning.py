import pandas as pd
from typing import Any, Dict, Generator

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.schema import DataSchema


class CleaningModule(PipelineModule):
    input_schema = DataSchema(name="CleaningInput", payload_type="any", version="1.0")
    output_schema = DataSchema(name="CleaningOutput", payload_type="any", version="1.0")

    def run(self, data: Any = None) -> Any:
        if data is None:
            raise ValueError("CleaningModule requires input data")

        rules = self.config.get("rules", {})

        if hasattr(data, "__iter__") and not hasattr(data, "shape"):
            return (self._clean_frame(chunk, rules) for chunk in data)

        return self._clean_frame(data, rules)

    def _clean_frame(self, df: pd.DataFrame, rules: Dict[str, Any]) -> pd.DataFrame:
        cleaned = df.copy()

        if rules.get("drop_nulls"):
            subset = rules.get("drop_nulls_columns")
            before = len(cleaned)
            cleaned = cleaned.dropna(subset=subset) if subset else cleaned.dropna()
            self.log(f"Drop nulls: {before - len(cleaned)} rows removed")

        if rules.get("fill_nulls"):
            fill_map = rules.get("fill_nulls")
            cleaned = cleaned.fillna(fill_map)
            self.log(f"Filled null values with {fill_map}")

        if rules.get("drop_duplicates"):
            subset = rules.get("drop_duplicates_columns")
            before = len(cleaned)
            cleaned = cleaned.drop_duplicates(subset=subset)
            self.log(f"Drop duplicates: {before - len(cleaned)} rows removed")

        dtype_map = rules.get("dtype_map")
        if dtype_map:
            for col, dt in dtype_map.items():
                if col in cleaned.columns:
                    cleaned[col] = cleaned[col].astype(dt, errors="ignore")
            self.log(f"Coerced dtypes: {dtype_map}")

        self.state["rows"] = len(cleaned)
        return cleaned
