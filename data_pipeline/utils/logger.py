import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


def _build_log_record(record: logging.LogRecord) -> dict:
    payload = {
        "timestamp": record.asctime if hasattr(record, "asctime") else None,
        "level": record.levelname,
        "logger": record.name,
        "message": record.getMessage(),
        "module": record.module,
        "function": record.funcName,
        "line": record.lineno,
    }
    if record.exc_info:
        payload["exception"] = logging.Formatter().formatException(record.exc_info)
    return payload


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        record.asctime = self.formatTime(record, self.datefmt)
        return json.dumps(_build_log_record(record), default=str)


def get_logger(name: str, level: int = logging.INFO, path: Optional[str] = None, json_output: bool = True):
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    formatter = JsonFormatter() if json_output else logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    log_file = Path(path).expanduser() if path else Path(__file__).parent.parent / "pipeline.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    file_handler = RotatingFileHandler(log_file, maxBytes=5_000_000, backupCount=3)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
