from abc import ABC, abstractmethod
from typing import Any, Dict

class PipelineModule(ABC):
    def __init__(self, config: Dict[str, Any], name: str = None):
        self.config = config or {}
        self.name = name or self.__class__.__name__
        self.state = {}

    @abstractmethod
    def run(self, data: Any = None) -> Any:
        raise NotImplementedError

    def validate(self, data: Any = None) -> bool:
        return True

    def log(self, message: str):
        from data_pipeline.utils.logger import get_logger
        logger = get_logger(self.name)
        logger.info(message)

    def handle_failure(self, e: Exception):
        self.log(f"Error in module {self.name}: {e}")
        raise
