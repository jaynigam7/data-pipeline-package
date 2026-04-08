import pandas as pd
from pathlib import Path
from typing import Any, Dict
from sqlalchemy import create_engine

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.schema import DataSchema


class LoadingModule(PipelineModule):
    input_schema = DataSchema(name="LoadingInput", payload_type="any", version="1.0")
    output_schema = DataSchema(name="LoadingOutput", payload_type="any", version="1.0")

    def run(self, data: Any = None) -> Any:
        if data is None:
            raise ValueError("LoadingModule requires input data")

        output = self.config.get("output", {})

        if hasattr(data, "__iter__") and not hasattr(data, "shape"):
            return self._load_stream(data, output)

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
            except ImportError as exc:
                self.log(f"Skipping Parquet output (missing engine): {exc}")
            except Exception as exc:
                self.log(f"Parquet output failure: {exc}")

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

    def _load_stream(self, records: Any, output: Dict[str, Any]) -> Any:
        csv_path = output.get("csv")
        if not csv_path:
            raise ValueError("Streaming load requires a CSV output path")

        path = Path(csv_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)

        first_chunk = True
        for chunk in records:
            if first_chunk:
                chunk.to_csv(path, index=False, mode="w")
                first_chunk = False
            else:
                chunk.to_csv(path, index=False, header=False, mode="a")
        self.log(f"Exported streaming output to CSV: {path}")
        return path

    def _push_to_powerbi(self, data: pd.DataFrame, cfg: Dict[str, Any]):
        if not cfg.get("enabled", False):
            return

        self.log("Power BI push: started")
        export_path = Path(cfg.get("intermediate", "powerbi_data.csv")).expanduser()
        data.to_csv(export_path, index=False)
        self.log(f"Power BI ready file written to {export_path}")
