import pandas as pd
from typing import Any, Dict

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.schema import DataSchema


class TransformationModule(PipelineModule):
    input_schema = DataSchema(name="TransformationInput", payload_type="any", version="1.0")
    output_schema = DataSchema(name="TransformationOutput", payload_type="any", version="1.0")

    def run(self, data: Any = None) -> Any:
        if data is None:
            raise ValueError("TransformationModule requires input data")

        if hasattr(data, "__iter__") and not hasattr(data, "shape"):
            return (self._transform_frame(chunk) for chunk in data)

        return self._transform_frame(data)

    def _transform_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        transformed = df.copy()
        transform = self.config.get("transform", {})

        if transform.get("filter"):
            query = transform.get("filter")
            transformed = transformed.query(query)
            self.log(f"Applied filter: {query}")

        if transform.get("aggregations"):
            agg_cfg = transform.get("aggregations")
            group_by = agg_cfg.get("group_by")
            agg_map = agg_cfg.get("agg")
            if group_by and agg_map:
                transformed = transformed.groupby(group_by).agg(agg_map).reset_index()
                self.log(f"Applied aggregations: {group_by} {agg_map}")

        if transform.get("feature_engineering"):
            for feature in transform.get("feature_engineering"):
                expr = feature.get("expression")
                name = feature.get("new_column")
                if expr and name:
                    transformed[name] = transformed.eval(expr)
                    self.log(f"Created feature {name} with expr {expr}")

        self.state["rows"] = len(transformed)
        return transformed
