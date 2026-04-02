import pandas as pd
from typing import Any, Dict
from sqlalchemy import create_engine
from data_pipeline.core.module_base import PipelineModule


class DBIngestor(PipelineModule):
    def run(self, data: Any = None) -> pd.DataFrame:
        cfg = self.config
        uri = cfg.get("uri")
        query = cfg.get("query")
        if not uri or not query:
            raise ValueError("DBIngestor requires 'uri' and 'query'")

        engine = create_engine(uri)
        df = pd.read_sql(query, engine)
        self.state["rows"] = len(df)
        self.log(f"Loaded {len(df)} rows from DB query")
        return df

    def validate(self, data: Any = None) -> bool:
        return data is not None and hasattr(data, "shape")
