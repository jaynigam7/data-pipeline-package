import pandas as pd
from pathlib import Path
from typing import Any, Dict

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.schema import DataSchema


class CSVIngestor(PipelineModule):
    output_schema = DataSchema(name="CSVSource", payload_type="any", version="1.0")

    def run(self, data: Any = None) -> Any:
        cfg = self.config
        path_str = cfg.get("path")
        if not path_str:
            raise ValueError("CSVIngestor requires 'path'")

        path = Path(path_str).expanduser()
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        read_options = cfg.get("read_options", {})
        chunksize = cfg.get("chunksize")

        if chunksize:
            iterator = pd.read_csv(path, chunksize=chunksize, **read_options)
            self.state["chunksize"] = chunksize
            self.log(f"Loaded CSV in streaming mode from {path} with chunksize={chunksize}")
            return iterator

        df = pd.read_csv(path, **read_options)
        self.state["rows"] = len(df)
        self.log(f"Loaded {len(df)} rows from CSV {path}")
        return df
