# API Overview

The component has no HTTP API. Its interface is:

- the **command line** of `anomaly_detector.py`, used by the scheduled jobs and for local runs (see [Parameters](parameters.md));
- the **JSON report files** each run writes (see [Report Format](report-format.md)).

## Modes

| Mode | Flags | Typical window | Output |
|------|-------|----------------|--------|
| Point anomalies | `--end`, `--window` | hours | point anomalies per station and variable |
| Comprehensive | `--end`, `--window`, `--comprehensive` | 7 days (168 h) | point anomalies, subsequence anomalies and a status per station |
| Subsequence only | `--end`, `--window`, `--subsequence-only` | days | subsequence anomalies per station and variable |
| Sensor health | `--health-check`, `--days` | 30 days | health status per station |

Add `--spatial-verify` to the first two modes to label point anomalies as weather events or device failures.

## Scheduled runs in DataGEMS

The two CronJobs run these commands through the runner:

```bash
# anomaly-detector, every 6 hours
python -u runner/run_anomaly.py anomaly_detector.py \
    --end NOW --window 168 --comprehensive --spatial-verify

# sensor-health-check, daily
python -u runner/run_anomaly.py anomaly_detector.py \
    --health-check --days 30
```

In the cluster the runner file is mounted into the container rather than run from the repository checkout. It adds `--output-json` with the report path on the shared storage (see [Datastores](datastore.md)).

## Reading the reports

There is no download endpoint yet. Services in the cluster can read the files from the shared S3 storage, for example `latest.json` of a dataset:

```python
import json

with open("/s3/anomaly-detection/<dataset id>/anomaly/latest.json") as f:
    stations = json.load(f)

for s in stations:
    print(s["station_id"], s["summary"]["overall_status"])
```

How NOA and DataGEMS users will access the reports (an endpoint, its authorization, and a user interface) is still being agreed. See [Security](security.md#authorization).
