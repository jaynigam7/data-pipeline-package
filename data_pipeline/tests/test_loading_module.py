import pandas as pd
import os
from data_pipeline.loading.loader import LoadingModule


def test_loading_module_csv(tmp_path):
    df = pd.DataFrame({"a": [1, 2]})
    out_path = tmp_path / "out.csv"
    mod = LoadingModule({"output": {"csv": str(out_path)}})
    mod.run(df)
    assert out_path.exists()
