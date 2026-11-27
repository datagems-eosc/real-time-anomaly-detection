# Parameters

## anomaly_detector.py

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--end TIME` | none | End of the analysis window: `NOW` (container clock) or a timestamp such as `"2026-11-21 06:00:00"`. Required for all modes except `--health-check`. |
| `--window HOURS` | none | Length of the analysis window in hours, counted back from `--end`. Required for all modes except `--health-check`. |
| `--comprehensive` | off | Point and subsequence detection, with a summary and status per station. |
| `--subsequence-only` | off | Subsequence detection only. |
| `--health-check` | off | Long-term sensor health check instead of anomaly detection. |
| `--days N` | `30` | Number of days for `--health-check`, counted back from now. |
| `--temporal-method NAME` | `3sigma` | Point anomaly method: `3sigma`, `zscore`, `arima` or `isolation_forest`. See [Detection Methods](detection-methods.md#point-anomalies). |
| `--spatial-verify` | off | Compare each point anomaly with neighboring stations and label it. |
| `--subseq-window N` | automatic | Subsequence length in observations. Estimated from the data when omitted. |
| `--station ID` | all stations | Analyze one station only, for example `dodoni`. |
| `--output-json PATH` | none | Write the results to a JSON file. With `--health-check` and no path, a file `health_report_<timestamp>.json` is written in the working directory. |
| `--pg-url URL` | from environment | PostgreSQL connection string `postgresql://user:password@host:port/db`. |
| `--db PATH` | `weather_stream.db` | SQLite file, used when no PostgreSQL connection is configured. |

### Database selection

1. `--pg-url`, if given.
2. Otherwise a PostgreSQL URL built from `POSTGRES_TIMESCALE_HOST`, `POSTGRES_TIMESCALE_PORT` (default `5432`), `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` (default `ds_weather_stream`), when host, user and password are set.
3. Otherwise the SQLite file from `--db`.

In the cluster the runner sets the `POSTGRES_TIMESCALE_*` and `POSTGRES_DB` variables from the MoMa dataset profile, so none of these flags is used.

## runner/run_anomaly.py

```bash
python runner/run_anomaly.py <script> [script arguments...]
```

The runner imports `<script>` (for example `anomaly_detector.py`) from the working directory and runs its `main()` with the remaining arguments. It is configured through environment variables only; see [Configuration](configuration.md).
