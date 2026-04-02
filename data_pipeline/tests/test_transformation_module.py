import pandas as pd
from data_pipeline.transformation.transformation import TransformationModule


def test_transformation_module():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [10, 20, 30]})
    mod = TransformationModule({"transform": {"filter": "a > 1", "feature_engineering": [{"new_column": "c", "expression": "a + b"}]}})
    out = mod.run(df)
    assert "c" in out.columns
    assert out.shape[0] == 2
