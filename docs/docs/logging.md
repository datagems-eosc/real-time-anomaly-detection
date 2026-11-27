# Logging

## Log format

The runs write plain text to standard output, which Kubernetes keeps as the log of each Job's pod. There is no structured (JSON) logging yet.

A successful anomaly run logs, in this order:

```text
Database connection resolved from MoMa dataset <dataset id>: <host>:<port>/ds_weather_stream
📦 Using PostgreSQL URL from environment variables
🔌 Connected to PostgreSQL: postgresql://<user>:***@<host>:<port>/ds_weather_stream
################################################################################
📊 COMPREHENSIVE ANOMALY ANALYSIS
...                      (summary per station)
✅ Results exported to: /s3/anomaly-detection/<dataset id>/anomaly/<timestamp>.json
Report stored at /s3/anomaly-detection/<dataset id>/anomaly/<timestamp>.json (and latest.json)
```

The database password is replaced by `***` in all output.

## Correlation Identifier

Not used: each run is independent and calls no service on behalf of a user. The Job name (for example `anomaly-detector-29920680`) and the report file name identify a run.

## Troubleshooting Logs

```bash
kubectl -n <namespace> get jobs -l app=anomaly-detector
kubectl -n <namespace> logs job/<job name>
```

The CronJobs keep the last 3 successful and 3 failed anomaly Jobs, and the last 7 successful and 3 failed health-check Jobs. The meaning of the failure messages is listed in [Status & Error Codes](error-codes.md#failure-messages-from-the-runner).

## Accounting Logs

The component does not send accounting events yet.
