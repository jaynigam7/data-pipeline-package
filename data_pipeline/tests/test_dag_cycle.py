import pytest

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.orchestrator import PipelineOrchestrator, CircularDependencyError
from data_pipeline.config.schema import PipelineConfig


class DummyModule(PipelineModule):
    def run(self, data=None):
        return data


def test_cycle_detection_raises_error():
    config = PipelineConfig()
    orchestrator = PipelineOrchestrator(config)

    first = DummyModule({}, name="first", depends_on=["third"])
    second = DummyModule({}, name="second", depends_on=["first"])
    third = DummyModule({}, name="third", depends_on=["second"])

    orchestrator.add_module(first)
    orchestrator.add_module(second)
    orchestrator.add_module(third)

    with pytest.raises(CircularDependencyError):
        orchestrator.run()
