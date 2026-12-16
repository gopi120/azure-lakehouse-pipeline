# Azure Lakehouse Pipeline (Local Portfolio Edition)

A compact, runnable data engineering project that demonstrates ingestion, incremental processing, transformation, data quality checks, and curated output. It is designed to run locally with Python and public CSV data; the architecture notes explain how the same concepts map to Azure Data Factory, Databricks, and Delta Lake.

> This repository is an independent portfolio demonstration. It is not connected to an Azure account and contains no employer or sensitive data.

## Data flow

```mermaid
flowchart LR
  A[Public CSV source] --> B[Ingestion and watermark]
  B --> C[Validation]
  C --> D[Transform and deduplicate]
  D --> E[Curated Parquet output]
```

## Features

- Configurable input and output paths
- Incremental loading using a configurable date field and saved watermark
- Schema and required-field validation
- Duplicate removal and normalized column names
- Parquet output partitioned by event date
- Run summary with row counts and rejected records

## Quick start

Requirements: Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Place a CSV at `data/input.csv` with these columns:

```text
event_id,event_time,category,amount
```

Then run:

```bash
python -m src.pipeline --input data/input.csv --output data/curated --watermark data/watermark.json
```

The pipeline writes partitioned Parquet files under `data/curated/` and updates the watermark only after successful processing. Do not commit real or sensitive datasets.

## Quality rules

- `event_id` and `event_time` must be present.
- `event_time` must parse as a timestamp.
- Duplicate `event_id` records are reduced to the latest event.
- `amount`, when present, must be numeric and non-negative.
- Invalid rows are written to a quarantine CSV with a reason.

## Project structure

```text
src/       Pipeline implementation
 tests/     Automated checks
 data/      Local inputs and generated outputs (ignored by Git)
 docs/      Architecture and design notes
```

## Azure mapping

| Local demonstration | Azure equivalent |
| --- | --- |
| Command-line run | Azure Data Factory orchestration |
| Python transformations | Databricks with PySpark |
| Parquet output | Delta Lake tables in ADLS Gen2 |
| JSON watermark | Pipeline metadata / control table |
| Local logs and rejects | Azure Monitor / governed quarantine location |

## Next improvements

Add unit and integration coverage, a Docker image, CI checks, a Delta Lake backend, and a deployment guide for an Azure sandbox.
