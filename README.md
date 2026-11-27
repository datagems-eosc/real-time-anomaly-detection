# Real-Time Anomaly Detection

Anomaly detection for the NOA weather station data in [DataGEMS](https://datagems-eosc.github.io/) (weather pilot UC3P5, Station Data Anomaly Detection over Greece).

Every 6 hours the component analyzes the last 7 days of each station for unusual values and unusual patterns, and compares each finding with neighboring stations to tell weather events from sensor faults. Once a day it checks the last 30 days for slowly failing sensors. Results are written as JSON reports.

**Documentation: https://datagems-eosc.github.io/real-time-anomaly-detection/latest/**

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt psycopg2-binary

# Collect the public NOA feed into a local SQLite file (leave it running for a few hours)
python streaming_collector_sqlite.py --continuous --interval 600

# Anomaly detection over the last 24 hours, with spatial verification
python anomaly_detector.py --end NOW --window 24 --comprehensive --spatial-verify --output-json anomaly.json

# Sensor health over the last 7 days
python anomaly_detector.py --health-check --days 7 --output-json health.json
```

To use a PostgreSQL/TimescaleDB database instead of SQLite, set `POSTGRES_TIMESCALE_HOST`, `POSTGRES_TIMESCALE_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB`, or pass `--pg-url`.

## Repository layout

| Path | Content |
|------|---------|
| `anomaly_detector.py` | Point, subsequence and spatial anomaly detection; long-term sensor health check. |
| `runner/` | Wrapper used in the DataGEMS cluster: database location from MoMa, connection retries, report storage. |
| `streaming_collector_sqlite.py` | Collector for the NOA station feed (local development). |
| `visualize_anomalies.py`, `generate_map.py` | Interactive maps of anomalies and of the station network. |
| `view_data.py` | Inspect a local SQLite database. |
| `streaming_profiler.py` | Sliding-window column statistics (see `PROFILER_README.md`). |
| `tests/` | End-to-end test scripts. |
| `docs/` | Documentation sources (MkDocs, DataGEMS template). |
| `Dockerfile`, `docker-compose.yml` | Container image and a local TimescaleDB setup. |

## Documentation

The documentation in `docs/` is published to GitHub Pages with the **Deploy Docs (On-Demand)** workflow. To preview it locally:

```bash
pip install mkdocs mkdocs-material mike neoteroi-mkdocs pymdown-extensions
mkdocs serve -f docs/mkdocs.yml
```

## Funding

DataGEMS is a Research and Innovation Action funded by the European Union under the Horizon Europe Research and Innovation Programme via Grant Agreement No 101188416.
