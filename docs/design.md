# Design notes

## Processing contract

The batch job expects event_id and event_time. Optional category and amount fields pass through. Invalid required fields are quarantined. If amount exists, nonnumeric or negative values are quarantined. Records newer than the stored watermark are deduplicated by event_id, keeping the latest timestamp, then written as date-partitioned Parquet.

## Production considerations

This local example favors readability. A cloud deployment should use an atomic metadata update, idempotent writes, schema evolution controls, managed identity, secret storage, access logging, retry policies, and observable quality thresholds. The watermark should advance only after output commit. Delta Lake transactions would provide safer retries and upserts than writing plain Parquet files.
