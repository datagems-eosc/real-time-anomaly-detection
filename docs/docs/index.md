# Real-Time Anomaly Detection

The Real-Time Anomaly Detection component checks the observations of the weather stations that the National Observatory of Athens (NOA) operates and publishes to DataGEMS. It belongs to the DataGEMS weather pilot (UC3P5, Station Data Anomaly Detection over Greece).

It answers two questions:

1. **Is something unusual happening right now?** Every 6 hours it analyzes the last 7 days of observations of each station. It looks for single values that do not fit (point anomalies) and for stretches of time whose shape does not fit the rest of the series (subsequence anomalies).
2. **Is a sensor slowly failing?** Once a day it analyzes the last 30 days of each station and looks for chronic problems, such as a wind sensor that reports zero most of the time or barely changes.

## Telling weather from sensor faults

An unusual value can be a real weather event (a storm front, a sudden temperature drop) or a broken sensor. The component separates the two by comparing a station with its neighbors:

- If nearby stations show the same trend at the same time, the anomaly is labeled a **weather event**.
- If the neighbors do not follow the trend, it is labeled a **device failure**.
- If the evidence is weak, it is labeled **suspected**; if the station has no usable neighbors, the anomaly stays **unverified**.

See [Detection Methods](detection-methods.md) for the exact rules and [Station Network](station-network.md) for which stations count as neighbors.

## What it monitors

| Variable | Column | Unit |
|----------|--------|------|
| Air temperature | `temp_out` | °C |
| Relative humidity | `out_hum` | % |
| Wind speed | `wind_speed` | km/h |
| Barometric pressure | `bar` | hPa |

The long-term health check currently covers the wind speed sensor.

## How it runs in DataGEMS

The component runs as two Kubernetes CronJobs in the DataGEMS cluster. It reads the observations that the platform's NOA ingestion pipeline stores in a TimescaleDB database, finds that database through the dataset's profile in the DataGEMS metadata service (MoMa), and writes each report as a JSON file to the shared DataGEMS S3 storage. It exposes no HTTP endpoint. See [Architecture](architecture.md).

## Where to go next

- [Architecture](architecture.md): components, data flow and schedules.
- [API Overview](api-overview.md): the command-line interface and the report files.
- [Onboarding](onboarding.md): run it on your own machine.
