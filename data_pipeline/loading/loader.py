import pandas as pd
from pathlib import Path
from typing import Any, Dict
from data_pipeline.core.module_base import PipelineModule
from sqlalchemy import create_engine


class LoadingModule(PipelineModule):
    def run(self, data: Any = None) -> Any:
        if data is None:
            raise ValueError("LoadingModule requires input data")

        output = self.config.get("output", {})

        if output.get("csv"):
            path = Path(output.get("csv")).expanduser()
            path.parent.mkdir(parents=True, exist_ok=True)
            data.to_csv(path, index=False)
            self.log(f"Exported data to CSV: {path}")

        if output.get("parquet"):
            path = Path(output.get("parquet")).expanduser()
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                data.to_parquet(path, index=False)
                self.log(f"Exported data to Parquet: {path}")
            except ImportError as e:
                self.log(f"Skipping Parquet output (missing engine): {e}")
            except Exception as e:
                self.log(f"Parquet output failure: {e}")

        if output.get("database"):
            db_cfg = output.get("database")
            uri = db_cfg.get("uri")
            table_name = db_cfg.get("table")
            if not uri or not table_name:
                raise ValueError("database output requires uri and table")
            engine = create_engine(uri)
            data.to_sql(table_name, engine, if_exists=db_cfg.get("if_exists", "replace"), index=False)
            self.log(f"Loaded data into database table {table_name}")

        if output.get("powerbi"):
            self._push_to_powerbi(data, output.get("powerbi"))

        return data

    def _push_to_powerbi(self, data: pd.DataFrame, cfg: Dict[str, Any]):
        # Optional integration with Power BI REST API (placeholder)
        # Users can plug in their own implementation.
        if not cfg.get("enabled", False):
            return

        self.log("Power BI push: started")
        # NOTE: real implementation would require auth + dataset APIs.
        # Here we save to intermediate files for Power BI ingestion.
        export_path = Path(cfg.get("intermediate", "powerbi_data.csv")).expanduser()
        data.to_csv(export_path, index=False)
        self.log(f"Power BI ready file written to {export_path}")

    def validate(self, data: Any = None) -> bool:
        return data is not None
