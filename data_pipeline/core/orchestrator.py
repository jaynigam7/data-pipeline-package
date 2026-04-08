from __future__ import annotations

from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, Iterable, List, Optional

from data_pipeline.config.schema import PipelineConfig
from data_pipeline.core.module_base import PipelineModule
from data_pipeline.state.checkpoint import CheckpointStore
from data_pipeline.utils.logger import get_logger


class CircularDependencyError(ValueError):
    pass


class PipelineOrchestrator:
    def __init__(self, config: PipelineConfig, checkpoint_store: Optional[CheckpointStore] = None):
        self.config = config
        self.modules: Dict[str, PipelineModule] = {}
        self.logger = get_logger(
            "PipelineOrchestrator",
            level=getattr(__import__("logging"), config.pipeline.logging.level.upper(), __import__("logging").INFO),
            path=config.pipeline.logging.path,
            json_output=config.pipeline.logging.json_output,
        )
        self.checkpoint = checkpoint_store or CheckpointStore(config.pipeline.checkpoint_path)
        self.parallel_workers = config.pipeline.parallel_workers

    def add_module(self, module: PipelineModule) -> None:
        if module.name in self.modules:
            raise ValueError(f"Module {module.name} has already been added")

        if module.depends_on is None and len(self.modules) > 0:
            module.depends_on = [next(reversed(self.modules))]

        self.modules[module.name] = module
        self.logger.info(f"Added module: {module.name}")

    def remove_module(self, module_name: str) -> None:
        if module_name in self.modules:
            del self.modules[module_name]
            self.logger.info(f"Removed module: {module_name}")

    def _build_graph(self) -> tuple[Dict[str, set[str]], Dict[str, set[str]]]:
        graph: Dict[str, set[str]] = {}
        reverse_graph: Dict[str, set[str]] = defaultdict(set)

        for name, module in self.modules.items():
            dependencies = set(module.depends_on or [])
            for dependency in dependencies:
                if dependency not in self.modules:
                    raise ValueError(f"Module {name} depends on unknown module {dependency}")
                reverse_graph[dependency].add(name)
            graph[name] = dependencies

        return graph, reverse_graph

    def _validate_schema_compatibility(self) -> None:
        for name, module in self.modules.items():
            for dependency_name in module.depends_on or []:
                upstream_module = self.modules[dependency_name]
                if module.input_schema is None or upstream_module.output_schema is None:
                    continue
                if not upstream_module.output_schema.is_compatible_with(module.input_schema):
                    raise ValueError(
                        f"Module {name} cannot accept output from {dependency_name}: "
                        f"{upstream_module.output_schema.payload_type} -> {module.input_schema.payload_type}"
                    )

    def _detect_cycle(self, graph: Dict[str, set[str]], reverse_graph: Dict[str, set[str]]) -> None:
        graph_copy = {name: set(dependencies) for name, dependencies in graph.items()}
        queue = deque([name for name, dependencies in graph_copy.items() if not dependencies])
        processed: List[str] = []

        while queue:
            node = queue.popleft()
            processed.append(node)
            for child in reverse_graph.get(node, []):
                graph_copy[child].remove(node)
                if not graph_copy[child]:
                    queue.append(child)

        if len(processed) != len(graph):
            remaining = set(graph) - set(processed)
            raise CircularDependencyError(f"Circular dependency detected among: {sorted(remaining)}")

    def _execute_module(self, module_name: str, upstream_results: Dict[str, Any]) -> Any:
        module = self.modules[module_name]
        self.logger.info(f"Executing module {module_name}")
        return module.execute(upstream_results, self.checkpoint)

    def run(self, resume: bool = False) -> Dict[str, Any]:
        graph, reverse_graph = self._build_graph()
        self._detect_cycle(graph, reverse_graph)
        self._validate_schema_compatibility()

        results: Dict[str, Any] = {}
        completed_modules = set()

        if resume:
            for module_name in self.checkpoint.list_completed_modules():
                if module_name in self.modules:
                    try:
                        results[module_name] = self.checkpoint.load_module_output(module_name)
                        completed_modules.add(module_name)
                        self.logger.info(f"Resuming from checkpoint: {module_name}")
                    except Exception:
                        self.logger.warning(f"Skipping checkpointed module {module_name} because output could not be loaded")

        for completed_module in completed_modules:
            for child in reverse_graph.get(completed_module, []):
                graph[child].discard(completed_module)

        ready = [name for name, deps in graph.items() if not deps and name not in completed_modules]

        while ready:
            batch = list(ready)
            ready.clear()
            with ThreadPoolExecutor(max_workers=min(self.parallel_workers, len(batch))) as executor:
                futures = {
                    executor.submit(self._execute_module, name, {dep: results[dep] for dep in self.modules[name].depends_on or []}): name
                    for name in batch
                }
                for future in as_completed(futures):
                    module_name = futures[future]
                    results[module_name] = future.result()
                    completed_modules.add(module_name)

            for module_name in batch:
                for child in reverse_graph.get(module_name, []):
                    graph[child].discard(module_name)
                    if not graph[child] and child not in completed_modules:
                        ready.append(child)

        if len(completed_modules) != len(self.modules):
            unresolved = set(self.modules) - completed_modules
            self.logger.error(f"Pipeline did not complete all modules: {unresolved}")
            raise RuntimeError(f"Pipeline execution incomplete. Unresolved modules: {sorted(unresolved)}")

        self.logger.info("Pipeline completed successfully")
        return results
