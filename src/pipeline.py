"""Small local data pipeline demonstrating incremental batch processing."""
from __future__ import annotations
import argparse
import json
import logging
from pathlib import Path
from uuid import uuid4
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
REQUIRED = {"event_id", "event_time"}


def run(input_path: Path, output_dir: Path, watermark_path: Path) -> dict:
    frame = pd.read_csv(input_path)
    frame.columns = [str(c).strip().lower().replace(" ", "_") for c in frame.columns]
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    frame["event_time"] = pd.to_datetime(frame["event_time"], errors="coerce", utc=True)
    invalid = frame[frame["event_id"].isna() | frame["event_time"].isna()].copy()
    invalid["reject_reason"] = "missing event_id or invalid event_time"
    good = frame.drop(index=invalid.index).copy()
    if "amount" in good.columns:
        good["amount"] = pd.to_numeric(good["amount"], errors="coerce")
        bad_amount = good[good["amount"].isna() | (good["amount"] < 0)].copy()
        bad_amount["reject_reason"] = "amount must be numeric and non-negative"
        invalid = pd.concat([invalid, bad_amount], ignore_index=True)
        good = good.drop(index=bad_amount.index)
    previous = None
    if watermark_path.exists():
        previous = json.loads(watermark_path.read_text()).get("event_time")
    if previous:
        good = good[good["event_time"] > pd.Timestamp(previous)]
    good = good.sort_values("event_time").drop_duplicates("event_id", keep="last")
    output_dir.mkdir(parents=True, exist_ok=True)
    run_id = uuid4().hex[:12]
    for event_date, group in good.groupby(good["event_time"].dt.strftime("%Y-%m-%d")):
        target = output_dir / f"event_date={event_date}"
        target.mkdir(parents=True, exist_ok=True)
        group.to_parquet(target / f"part-{run_id}.parquet", index=False)
    if not invalid.empty:
        invalid.to_csv(output_dir / "quarantine.csv", index=False)
    max_time = good["event_time"].max() if not good.empty else None
    if max_time is not None:
        watermark_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_watermark = watermark_path.with_suffix(watermark_path.suffix + ".tmp")
        temporary_watermark.write_text(json.dumps({"event_time": max_time.isoformat()}, indent=2))
        temporary_watermark.replace(watermark_path)
    summary = {"input_rows": int(len(frame)), "accepted_rows": int(len(good)), "rejected_rows": int(len(invalid)), "max_event_time": max_time.isoformat() if max_time is not None else None}
    logging.info("Run summary: %s", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--watermark", type=Path, required=True)
    args = parser.parse_args()
    run(args.input, args.output, args.watermark)

if __name__ == "__main__":
    main()
