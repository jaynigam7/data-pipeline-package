import pandas as pd
from typing import Any, Dict
from data_pipeline.core.module_base import PipelineModule


class CSVIngestor(PipelineModule):
    def run(self, data: Any = None) -> pd.DataFrame:
        cfg = self.config
        path = cfg.get("path")
        if not path:
            raise ValueError("CSVIngestor requires 'path'")

        df = pd.read_csv(path, **cfg.get("read_options", {}))
        self.state["rows"] = len(df)
        self.log(f"Loaded {len(df)} rows from CSV {path}")
        return df

    def validate(self, data: Any = None) -> bool:
        if data is None:
            return False
        return hasattr(data, "shape") and data.shape[0] > 0
