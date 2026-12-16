# Azure Lakehouse Pipeline (Local Portfolio Edition)

A compact local data engineering demonstration of batch ingestion, incremental processing, validation, deduplication, and partitioned Parquet output. The architecture notes show how these patterns map to Azure Data Factory, Databricks, and Delta Lake.

> Independent portfolio work using synthetic data. It is not deployed in Azure and contains no employer or sensitive data.

## Features

- Configurable input and output paths
- Incremental processing using a saved event-time watermark
- Required-field and amount validation with quarantine output
- Latest-record deduplication within each batch
- Date-partitioned Parquet output with unique file names
- Run summary and automated end-to-end checks

## Quick start

Requirements: Python 3.10 or newer.

~~~bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
~~~

Run the included synthetic example:

~~~bash
python -m src.pipeline --input data/sample.csv --output data/curated --watermark data/watermark.json
~~~

The sample includes a repeated event, an invalid timestamp, and a negative amount. Expected run summary: **5 input rows, 2 accepted, 2 rejected**. The repeated event is reduced to its latest record. Re-running the same input processes zero accepted rows because the watermark has advanced.

For automated checks:

~~~bash
pip install -r requirements-dev.txt
python -m pytest -q
~~~

## Use your own CSV

Place input.csv in data/ with these columns, then run the command above using data/input.csv as the input path.

~~~text
event_id,event_time,category,amount
~~~

## Output layout

- data/curated/event_date=YYYY-MM-DD/part-ID.parquet — accepted records
- data/curated/quarantine.csv — records that failed validation
- data/watermark.json — newest successfully processed event time

Generated outputs and watermarks are ignored by Git. Do not commit real or sensitive data.

## Azure mapping

| Local demonstration | Azure equivalent |
| --- | --- |
| Command-line run | Azure Data Factory orchestration |
| Python transformations | Databricks with PySpark |
| Parquet output | Delta Lake tables in ADLS Gen2 |
| JSON watermark | Pipeline metadata / control table |
| Local logs and rejects | Azure Monitor / governed quarantine location |

## Known scope

This learning project uses a local CSV and Parquet files. It demonstrates core batch processing patterns; it does not connect to Azure services or implement production-grade distributed locking and recovery.
