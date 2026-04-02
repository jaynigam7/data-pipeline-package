import pandas as pd
from typing import Any, Dict
from data_pipeline.core.module_base import PipelineModule


class JSONIngestor(PipelineModule):
    def run(self, data: Any = None) -> pd.DataFrame:
        cfg = self.config
        path = cfg.get("path")
        if not path:
            raise ValueError("JSONIngestor requires 'path'")

        df = pd.read_json(path, **cfg.get("read_options", {}))
        self.state["rows"] = len(df)
        self.log(f"Loaded {len(df)} rows from JSON {path}")
        return df

    def validate(self, data: Any = None) -> bool:
        return data is not None and hasattr(data, "shape")
