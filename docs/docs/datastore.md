# Data Stores

## Source: weather observations (read only)

The component reads the TimescaleDB database `ds_weather_stream`, which the DataGEMS NOA ingestion pipeline keeps up to date. Its location (host, port, database name) is taken from the weather dataset's profile in MoMa at the start of every run.

It reads two tables:

**`stations`**: one row per station.

| Column | Type | Used for |
|--------|------|----------|
| `station_id` | text | station key |
| `station_name_en` | text | display |
| `latitude`, `longitude` | double | neighbor search |
| `elevation` | double | neighbor search |

**`observations`**: one row per station and timestamp (a TimescaleDB hypertable on `time`).

| Column | Type | Used for |
|--------|------|----------|
| `time` | timestamp | analysis window |
| `station_id` | text | station key |
| `temp_out` | double | temperature (°C) |
| `out_hum` | double | relative humidity (%) |
| `wind_speed` | double | wind speed (km/h) |
| `bar` | double | pressure (hPa) |
| `rain` | double | read, not analyzed |

## Output: JSON reports (shared S3 storage)

Each run writes one JSON file to the shared DataGEMS S3 storage. The storage is mounted in the containers through the namespace's S3 volume claim (`dg-s3-<environment>-pvc-<namespace>`), and the component writes under its own folder, set by `REPORT_DIR` (`/s3/anomaly-detection`):

```text
<REPORT_DIR>/
  <dataset id>/
    anomaly/
      20261127T060012Z.json    # one file per run, UTC start time
      ...
      latest.json              # copy of the most recent successful run
    health/
      20261127T080009Z.json
      ...
      latest.json
```

- `<dataset id>` is the MoMa id of the weather dataset, so reports of different datasets never mix.
- `anomaly/` holds the results of the 6-hourly anomaly runs, `health/` those of the daily health checks.
- `latest.json` is replaced only after a run has finished successfully and written its report.

The file contents are described in [Report Format](report-format.md).

No retention policy is applied yet: every report is kept, about four anomaly reports and one health report per day.

## Local development

Without a PostgreSQL connection the detector reads a local SQLite file (`--db`, default `weather_stream.db`) with the same tables, as filled by `streaming_collector_sqlite.py`. Without `REPORT_DIR`, reports go to the path given with `--output-json`.
