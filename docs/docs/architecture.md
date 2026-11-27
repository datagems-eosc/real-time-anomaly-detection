# Service Architecture

## Overview

```text
NOA station feed
      |
      v
DataGEMS NOA ingestion pipeline
      |
      v
TimescaleDB (ds_weather_stream) ----------------+
                                                |  observations
DataGEMS AAI  -- access token ----------+       |
MoMa          -- database location -----+--> anomaly-detector CronJob (every 6 h)
Vault         -- credentials -----------+     sensor-health-check CronJob (daily)
                                                |
                                                v  JSON reports
                                        Shared DataGEMS S3 storage
```

The component is batch processing: there is no long-running service and no HTTP API. Each run starts a container, reads observations, writes one JSON report, and exits.

## Components

| Component | Kind | Schedule | What it does |
|-----------|------|----------|--------------|
| `anomaly-detector` | CronJob | every 6 hours (`0 */6 * * *`) | Point and subsequence anomaly detection over the last 168 hours, with spatial verification. |
| `sensor-health-check` | CronJob | daily at 08:00 (`0 8 * * *`) | Long-term sensor health check over the last 30 days. |

Both CronJobs use the same container image and run `anomaly_detector.py` through the runner in `runner/run_anomaly.py`. The runner prepares the environment before the detector starts:

1. **Database location.** It requests an access token from the DataGEMS AAI with the client-credentials grant (client `anomaly-detector`, scope `datagems`), reads the weather dataset from MoMa, and takes host, port and database name from the `contentUrl` of the dataset's `dg:DatabaseConnection` node. The deployment never configures these values directly.
2. **Credentials.** The database user and password, and the AAI client secret, come from Vault through a Kubernetes Secret.
3. **Connection retries.** Connections to PostgreSQL are retried (6 attempts, 5 seconds apart by default), and the password is removed from anything the detector prints.
4. **Report location.** The report is written to the shared S3 volume, under a path for the dataset and the kind of run. See [Datastores](datastore.md).

A run fails, rather than producing an empty report, when MoMa cannot be reached, the database coordinates or credentials are missing, the S3 volume is not mounted, or no report was written.

## Data flow of one anomaly run

1. Read the list of stations from the `stations` table.
2. For each station, read the last 168 hours of `observations`.
3. Detect point anomalies per variable with the configured method (3-sigma by default).
4. For each point anomaly, compare the station's trend with its neighbors' and label it (weather event, device failure, suspected or unverified).
5. Detect subsequence anomalies per variable with the Matrix Profile.
6. Summarize per station and give it an overall status (`normal`, `attention`, `warning`, `critical`).
7. Write all station results to one JSON file.

## Other scripts in the repository

| Script | Purpose |
|--------|---------|
| `streaming_collector_sqlite.py` | Collects the NOA feed into a local SQLite or PostgreSQL database. Used for local development; in DataGEMS the platform's ingestion pipeline fills the database. |
| `visualize_anomalies.py` | Builds an interactive HTML map with time series plots of detected anomalies. |
| `generate_map.py` | Builds the station network map shown on [Station Network](station-network.md). |
| `view_data.py` | Prints or exports the contents of a local SQLite database. |
| `streaming_profiler.py` | Computes column statistics over a sliding window, in the format of MoMa column statistics. See `PROFILER_README.md`. |
