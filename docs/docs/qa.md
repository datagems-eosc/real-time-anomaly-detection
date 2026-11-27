# Quality Assurance

## Code Analysis

No automated static analysis is set up yet.

## Code Metrics

Not collected yet.

## Vulnerability checks

No automated image or dependency scanning is set up yet. The image is based on `python:3.11-slim`, and the dependencies are listed in `requirements.txt`.

## Testing

The `tests/` folder holds shell scripts that run the detector end to end against the configured database (see [Parameters](parameters.md#database-selection)), or check the local SQLite file:

| Script | What it runs |
|--------|--------------|
| `tests/test_short_term_detection.sh` | point detection over 6 hours with `3sigma`, with spatial verification, and with `arima` |
| `tests/test_long_term_health.sh` | health check over 7 days, for all stations and for `dodoni` |
| `tests/run_best_detection.sh` | 6-hour point detection with `3sigma` and spatial verification, at `NOW` or a given time |
| `tests/test_data_collection.sh` | checks that the local SQLite file `weather_stream.db` exists and holds recent observations |

They check that the runs complete and print plausible results; they do not compare against expected values.

Before a deployment, a manual run of each scheduled job in the target environment is used to confirm that the database location is resolved from MoMa, that observations of all stations are read, and that the report is written to the shared storage.
