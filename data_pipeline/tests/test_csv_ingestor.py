import pandas as pd
import os
from data_pipeline.ingestion.csv_ingestor import CSVIngestor


def test_csv_ingestor(tmp_path):
    fp = tmp_path / "test.csv"
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    df.to_csv(fp, index=False)

    mod = CSVIngestor({"path": str(fp)})
    out = mod.run()
    assert out.shape == (2, 2)
