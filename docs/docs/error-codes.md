# Status & Error Codes

The component has no HTTP API, so there are no HTTP status codes. Its results are expressed by the exit code of each run and by status fields in the reports.

## Exit codes

| Exit code | Meaning |
|-----------|---------|
| `0` | The run finished and the report was written (and, in the cluster, `latest.json` was updated). |
| `1` | The run failed. The last lines of the log give the reason (see below). |
| `2` | Invalid command-line arguments, for example `--end` or `--window` missing in an anomaly mode. |

In Kubernetes, a failed run marks the Job as failed. The CronJobs retry a failed run up to two times and keep the last three failed Jobs for inspection.

## Failure messages from the runner

| Message | Cause |
|---------|-------|
| `Could not resolve the database connection from MoMa: ...` | AAI refused the client credentials, MoMa could not be reached, the dataset was not found, or its profile has no `dg:DatabaseConnection` with a `contentUrl`. |
| `REQUIRE_POSTGRES is set but ... is missing.` | Database host or credentials are missing, so the run would otherwise fall back to an empty local SQLite file. |
| `PostgreSQL connect attempt n/6 failed: ...` | The database did not answer; after the last attempt the run fails. |
| `REPORT_DIR is ... but ... is not mounted.` | The shared S3 volume is missing from the container. |
| `The run finished but wrote no report at ...` | The detector ended without an error but produced no file. |

## Status values in the reports

| Field | Values |
|-------|--------|
| Station `summary.overall_status` (anomaly) | `normal`, `attention`, `warning`, `critical` |
| Station `overall_status` (health) | `healthy`, `critical` |
| Station `status` | `no_data`, `insufficient_data` (only when there was nothing to analyze) |
| Point anomaly `type` | `weather_event`, `critical_failure`, `warning` |
| Subsequence event `severity` | `medium`, `high` |
