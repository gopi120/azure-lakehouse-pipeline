from pathlib import Path
import pandas as pd
import pytest
from src.pipeline import run


def test_rejects_missing_required_columns(tmp_path: Path):
    source = tmp_path / "input.csv"
    pd.DataFrame({"wrong": [1]}).to_csv(source, index=False)
    with pytest.raises(ValueError, match="Missing required columns"):
        run(source, tmp_path / "out", tmp_path / "watermark.json")
