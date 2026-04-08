from data_pipeline.config.schema import PipelineConfig
from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.orchestrator import PipelineOrchestrator
from data_pipeline.core.schema import DataSchema, ModuleRetryConfig


class FlakyModule(PipelineModule):
    input_schema = DataSchema(name="FlakyInput", payload_type="any", version="1.0", allow_none=True)
    output_schema = DataSchema(name="FlakyOutput", payload_type="dict", version="1.0")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.attempts = 0

    def run(self, data=None):
        self.attempts += 1
        if self.attempts < 2:
            raise RuntimeError("Transient failure")
        return {"status": "ok"}


def test_module_retry_policy_retries_and_succeeds():
    orchestrator = PipelineOrchestrator(PipelineConfig())
    module = FlakyModule(
        config={"retry": {"max_attempts": 3, "initial_backoff_seconds": 0.0, "max_backoff_seconds": 0.0}},
        name="flaky_module",
    )
    orchestrator.add_module(module)

    results = orchestrator.run()
    assert results["flaky_module"] == {"status": "ok"}
    assert module.attempts == 2
