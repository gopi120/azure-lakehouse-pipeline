from pathlib import Path
import pandas as pd
import pytest
from src.pipeline import run


def test_rejects_missing_required_columns(tmp_path: Path):
    source = tmp_path / "input.csv"
    pd.DataFrame({"wrong": [1]}).to_csv(source, index=False)
    with pytest.raises(ValueError, match="Missing required columns"):
        run(source, tmp_path / "out", tmp_path / "watermark.json")


def test_end_to_end_writes_curated_and_quarantine_outputs(tmp_path: Path):
    source = tmp_path / "input.csv"
    pd.DataFrame([
        {"event_id": "a", "event_time": "2025-01-01T09:00:00Z", "amount": 1},
        {"event_id": "a", "event_time": "2025-01-01T09:05:00Z", "amount": 2},
        {"event_id": "b", "event_time": "bad-time", "amount": 1},
        {"event_id": "c", "event_time": "2025-01-01T10:00:00Z", "amount": -1},
    ]).to_csv(source, index=False)
    output = tmp_path / "curated"
    watermark = tmp_path / "watermark.json"
    summary = run(source, output, watermark)
    assert summary["accepted_rows"] == 1
    assert summary["rejected_rows"] == 2
    files = list((output / "event_date=2025-01-01").glob("*.parquet"))
    assert len(files) == 1
    result = pd.read_parquet(files[0])
    assert result["event_id"].tolist() == ["a"]
    assert result["amount"].tolist() == [2]
    assert len(pd.read_csv(output / "quarantine.csv")) == 2
    assert watermark.exists()
    second_run = run(source, output, watermark)
    assert second_run["accepted_rows"] == 0
