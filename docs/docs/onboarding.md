# Onboarding Material

## References

- Repository: [datagems-eosc/real-time-anomaly-detection](https://github.com/datagems-eosc/real-time-anomaly-detection)
- NOA station network: [meteo.gr](https://www.meteo.gr/)
- Matrix Profile library: [STUMPY](https://stumpy.readthedocs.io/)

## Examples

See [Examples](examples.md).

## Tutorials

### Run it on your own machine

1. Install Python 3.11 and the dependencies:

    ```bash
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt psycopg2-binary
    ```

2. Get some data. Either collect the public NOA feed into a local SQLite file for a while:

    ```bash
    python streaming_collector_sqlite.py --continuous --interval 600   # writes weather_stream.db
    ```

    or point the detector at a PostgreSQL/TimescaleDB database with the same tables:

    ```bash
    export POSTGRES_TIMESCALE_HOST=localhost POSTGRES_USER=<user> POSTGRES_PASSWORD=<password>
    ```

3. Run the detector:

    ```bash
    python anomaly_detector.py --end NOW --window 24 --comprehensive --spatial-verify --output-json anomaly.json
    python anomaly_detector.py --health-check --days 7 --output-json health.json
    ```

4. Optionally look at the results on a map:

    ```bash
    python visualize_anomalies.py --end NOW --window 24 --comprehensive
    ```

The subsequence detection needs at least 20 observations per variable, so collect a few hours of data first.

`docker-compose.yml` starts a local TimescaleDB and the collector; set `POSTGRES_PASSWORD` in your shell or an `.env` file before `docker compose up`.

## Keep in touch

Make sure to follow the DataGEMS channels to get the latest news and references:

* [GitHub](https://github.com/datagems-eosc/)
* [Instagram](https://www.instagram.com/datagems_eosc)
* [X](https://x.com/datagems_eosc)
* [YoutTube](https://www.youtube.com/@DataGEMS-65n)
* [LinkedIn](https://www.linkedin.com/company/eosc-datagems)
* [Facebook](https://www.facebook.com/datagems.eosc/)
