# Automations

## Scheduled runs

| CronJob | Schedule | Command |
|---------|----------|---------|
| `anomaly-detector` | `0 */6 * * *` (every 6 hours) | `anomaly_detector.py --end NOW --window 168 --comprehensive --spatial-verify` |
| `sensor-health-check` | `0 8 * * *` (daily at 08:00) | `anomaly_detector.py --health-check --days 30` |

Both jobs use `concurrencyPolicy: Forbid`, so a run never overlaps the previous one, and are retried up to two times when they fail.

## Dockerfile

The `Dockerfile` builds a `python:3.11-slim` image with the packages from `requirements.txt` plus `psycopg2-binary` and `stumpy`, and the repository code in `/app`. The CronJobs override the default command to start the runner.

The runner files (`runner/run_anomaly.py`, `runner/moma_connection.py`) are currently mounted into the container from a ConfigMap by the deployment, so they can change without a new image.

## Docker image publishing

The image is currently built and pushed by hand. Moving the build to the DataGEMS GitHub Actions workflow for Docker images is planned.

## Vulnerability Scanning

Not set up yet.

## Static Code Analysis

Not set up yet.

## Code Metrics

Not set up yet.

## Documentation

This site is built with MkDocs and Material for MkDocs from the `docs/` folder, following the DataGEMS documentation template, and versioned with `mike`.

To publish a version, run the **Deploy Docs (On-Demand)** workflow (`.github/workflows/deploy-docs-on-demand.yml`) from the repository's Actions tab and enter the version, for example `0.1.0`. The workflow deploys that version to the `gh-pages` branch and points `latest` to it.

To preview locally:

```bash
pip install mkdocs mkdocs-material mike neoteroi-mkdocs pymdown-extensions
mkdocs serve -f docs/mkdocs.yml
```
