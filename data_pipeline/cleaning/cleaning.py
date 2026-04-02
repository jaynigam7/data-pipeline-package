import pandas as pd
from typing import Any, Dict
from data_pipeline.core.module_base import PipelineModule


class CleaningModule(PipelineModule):
    def run(self, data: Any = None) -> pd.DataFrame:
        if data is None:
            raise ValueError("CleaningModule requires input data")

        df = data.copy()

        rules = self.config.get("rules", {})

        if rules.get("drop_nulls"):
            subset = rules.get("drop_nulls_columns")
            before = len(df)
            df = df.dropna(subset=subset) if subset else df.dropna()
            self.log(f"Drop nulls: {before - len(df)} rows removed")

        if rules.get("fill_nulls"):
            fill_map = rules.get("fill_nulls")
            df = df.fillna(fill_map)
            self.log(f"Filled null values with {fill_map}")

        if rules.get("drop_duplicates"):
            subset = rules.get("drop_duplicates_columns")
            before = len(df)
            df = df.drop_duplicates(subset=subset)
            self.log(f"Drop duplicates: {before - len(df)} rows removed")

        dtype_map = rules.get("dtype_map")
        if dtype_map:
            for col, dt in dtype_map.items():
                if col in df.columns:
                    df[col] = df[col].astype(dt, errors="ignore")
            self.log(f"Coerced dtypes: {dtype_map}")

        self.state["rows"] = len(df)
        return df

    def validate(self, data: Any = None) -> bool:
        return data is not None and hasattr(data, "shape") and data.shape[0] >= 0
