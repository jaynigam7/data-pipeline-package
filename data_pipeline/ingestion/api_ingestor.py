import requests
import pandas as pd
from typing import Any, Dict
from data_pipeline.core.module_base import PipelineModule


class APIIngestor(PipelineModule):
    def run(self, data: Any = None) -> pd.DataFrame:
        cfg = self.config
        url = cfg.get("url")
        if not url:
            raise ValueError("APIIngestor requires 'url'")

        params = cfg.get("params")
        headers = cfg.get("headers")
        response = requests.get(url, params=params, headers=headers, timeout=cfg.get("timeout", 30))
        response.raise_for_status()

        payload = response.json()
        if isinstance(payload, dict) and cfg.get("record_path"):
            payload = payload.get(cfg["record_path"], [])

        df = pd.DataFrame(payload)
        self.state["rows"] = len(df)
        self.log(f"Loaded {len(df)} rows from API {url}")
        return df

    def validate(self, data: Any = None) -> bool:
        return data is not None and hasattr(data, "shape")
