from __future__ import annotations

import json
import os
import pickle
import sqlite3
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from data_pipeline.core.schema import DataSchema
from data_pipeline.utils.logger import get_logger


class CheckpointStore:
    def __init__(self, database_path: str):
        self.database_path = Path(database_path).expanduser()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(str(self.database_path), check_same_thread=False)
        self._lock = threading.Lock()
        self.logger = get_logger("CheckpointStore")
        self._create_tables()

    def _create_tables(self) -> None:
        with self._lock:
            cursor = self.connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS module_status (
                    module_name TEXT PRIMARY KEY,
                    status TEXT,
                    output_path TEXT,
                    schema_version TEXT,
                    message TEXT,
                    updated_at TEXT
                )
                """
            )
            self.connection.commit()

    def save_module_output(self, module_name: str, output: Any, schema: Optional[DataSchema] = None) -> Optional[str]:
        output_path = None
        try:
            output_path = self._serialize_output(module_name, output)
            self.record_status(module_name, "completed", output_path=output_path, schema_version=schema.version if schema else "unknown")
        except Exception as exc:
            self.logger.error(f"Failed to checkpoint output for {module_name}: {exc}")
            self.record_status(module_name, "completed", message=str(exc), schema_version=schema.version if schema else "unknown")
        return output_path

    def record_status(
        self,
        module_name: str,
        status: str,
        output_path: Optional[str] = None,
        schema_version: str = "unknown",
        message: Optional[str] = None,
    ) -> None:
        with self._lock:
            cursor = self.connection.cursor()
            cursor.execute(
                "REPLACE INTO module_status (module_name, status, output_path, schema_version, message, updated_at)"
                " VALUES (?, ?, ?, ?, ?, datetime('now'))",
                (module_name, status, output_path, schema_version, message or ""),
            )
            self.connection.commit()

    def list_completed_modules(self) -> List[str]:
        with self._lock:
            cursor = self.connection.cursor()
            cursor.execute("SELECT module_name FROM module_status WHERE status = 'completed'")
            return [row[0] for row in cursor.fetchall()]

    def load_module_output(self, module_name: str) -> Any:
        with self._lock:
            cursor = self.connection.cursor()
            cursor.execute("SELECT output_path FROM module_status WHERE module_name = ?", (module_name,))
            row = cursor.fetchone()
            if not row or not row[0]:
                raise ValueError(f"No checkpointed output available for module {module_name}")
            output_path = Path(row[0])

        if not output_path.exists():
            raise FileNotFoundError(f"Checkpoint file not found: {output_path}")

        suffix = output_path.suffix.lower()
        if suffix == ".json":
            with open(output_path, "r", encoding="utf-8") as handle:
                return json.load(handle)
        if suffix in {".pkl", ".pickle"}:
            with open(output_path, "rb") as handle:
                return pickle.load(handle)
        if suffix == ".csv":
            try:
                import pandas as pd

                return pd.read_csv(output_path)
            except ImportError as exc:
                raise ImportError("pandas is required to load checkpointed DataFrame output") from exc
        if suffix == ".parquet":
            try:
                import pandas as pd

                return pd.read_parquet(output_path)
            except ImportError as exc:
                raise ImportError("pandas and parquet engine are required to load checkpointed DataFrame output") from exc

        with open(output_path, "rb") as handle:
            return pickle.load(handle)

    def _serialize_output(self, module_name: str, output: Any) -> Optional[str]:
        module_path = self.database_path.parent / f"{module_name}_output"
        if hasattr(output, "shape"):
            try:
                import pandas as pd

                csv_path = module_path.with_suffix(".csv")
                output.to_csv(csv_path, index=False)
                self.logger.info(f"Saved DataFrame checkpoint for {module_name} to {csv_path}")
                return str(csv_path)
            except Exception:
                pickle_path = module_path.with_suffix(".pkl")
                with open(pickle_path, "wb") as handle:
                    pickle.dump(output, handle)
                return str(pickle_path)

        if isinstance(output, (dict, list, str)):
            json_path = module_path.with_suffix(".json")
            with open(json_path, "w", encoding="utf-8") as handle:
                json.dump(output, handle)
            return str(json_path)

        pickle_path = module_path.with_suffix(".pkl")
        with open(pickle_path, "wb") as handle:
            pickle.dump(output, handle)
        return str(pickle_path)

    def close(self) -> None:
        with self._lock:
            self.connection.close()
