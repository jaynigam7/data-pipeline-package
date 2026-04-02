import pandas as pd
from data_pipeline.validation.validation import ValidationModule


def test_validation_module_pass():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    mod = ValidationModule({"rules": {"row_count_min": 1, "not_null": ["a"]}})
    out = mod.run(df)
    assert out is not None
