from typing import Any, Dict

import pandas as pd

from data_pipeline.core.module_base import PipelineModule
from data_pipeline.core.schema import DataSchema


class SampleAggregationModule(PipelineModule):
    input_schema = DataSchema(
        name="SampleAggregationInput",
        payload_type="dataframe",
        version="1.0",
        required_fields=["amount", "country"],
    )
    output_schema = DataSchema(
        name="SampleAggregationOutput",
        payload_type="dataframe",
        version="1.0",
        required_fields=["country", "amount"],
    )

    def run(self, data: Any = None) -> Any:
        if data is None:
            raise ValueError("SampleAggregationModule requires a DataFrame input")

        frame = data.copy()
        grouped = frame.groupby("country").agg(total_amount=("amount", "sum")).reset_index()
        self.log(f"Aggregated {len(grouped)} country buckets")
        return grouped
