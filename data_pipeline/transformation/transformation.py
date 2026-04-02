import pandas as pd
from typing import Any, Dict
from data_pipeline.core.module_base import PipelineModule


class TransformationModule(PipelineModule):
    def run(self, data: Any = None) -> pd.DataFrame:
        if data is None:
            raise ValueError("TransformationModule requires input data")

        df = data.copy()
        transform = self.config.get("transform", {})

        if transform.get("filter"):
            query = transform.get("filter")
            df = df.query(query)
            self.log(f"Applied filter: {query}")

        if transform.get("aggregations"):
            agg_cfg = transform.get("aggregations")
            group_by = agg_cfg.get("group_by")
            agg_map = agg_cfg.get("agg")
            if group_by and agg_map:
                df = df.groupby(group_by).agg(agg_map).reset_index()
                self.log(f"Applied aggregations: {group_by} {agg_map}")

        if transform.get("feature_engineering"):
            for feature in transform.get("feature_engineering"):
                expr = feature.get("expression")
                name = feature.get("new_column")
                if expr and name:
                    df[name] = df.eval(expr)
                    self.log(f"Created feature {name} with expr {expr}")

        self.state["rows"] = len(df)
        return df

    def validate(self, data: Any = None) -> bool:
        return data is not None and hasattr(data, "shape")
