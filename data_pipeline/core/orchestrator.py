from typing import List, Dict, Any
import traceback

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.utils.logger import get_logger
from data_pipeline.utils.retry import retry

class PipelineOrchestrator:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.modules: List[PipelineModule] = []
        self.logger = get_logger("PipelineOrchestrator")

    def add_module(self, module: PipelineModule):
        self.modules.append(module)
        self.logger.info(f"Added module: {module.name}")

    def remove_module(self, module_name: str):
        self.modules = [m for m in self.modules if m.name != module_name]
        self.logger.info(f"Removed module: {module_name}")

    @retry(max_retries=3, wait_seconds=2)
    def run(self):
        data = None
        for module in self.modules:
            try:
                module.log("Starting")
                data = module.run(data)
                if not module.validate(data):
                    raise ValueError(f"Validation failed in module {module.name}")
                module.log("Completed")
            except Exception as e:
                module.log(f"Failed: {e}\n{traceback.format_exc()}")
                raise
        return data
