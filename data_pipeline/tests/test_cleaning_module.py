import pandas as pd
from data_pipeline.cleaning.cleaning import CleaningModule


def test_cleaning_module():
    df = pd.DataFrame({"a": [1, None, 3], "b": [1, 1, 1]})
    mod = CleaningModule({"rules": {"drop_nulls": True}})
    out = mod.run(df)
    assert out.shape[0] == 2
