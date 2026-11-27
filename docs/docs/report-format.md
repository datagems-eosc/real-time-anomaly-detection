# Report Format

Every report is a JSON array with one object per station. Timestamps inside the report are the database timestamps as text (`"YYYY-MM-DD HH:MM:SS"`); the report file name carries the UTC start time of the run.

## Comprehensive report (`anomaly/*.json`)

Written by `--comprehensive`, which is what the scheduled anomaly job runs.

```json
[
  {
    "station_id": "volos",
    "analysis_type": "comprehensive",
    "window_start": "2026-11-20 06:00:00",
    "window_end": "2026-11-27 05:50:00",
    "data_count": 1007,
    "timestamp": "2026-11-27T06:00:41.512345",
    "point_anomalies": {
      "wind_speed": {
        "name": "Wind",
        "unit": "km/h",
        "count": 2,
        "method": "3sigma",
        "statistics": {"mean": 6.1, "std": 4.3, "upper_bound": 19.0, "lower_bound": -6.8},
        "anomaly_records": [
          {
            "time": "2026-11-24 14:10:00",
            "value": 24.1,
            "deviation": 0.0,
            "type": "weather_event",
            "label": "🌧️ Weather Event",
            "desc": "Trend Consistent (Corr: 0.82)"
          }
        ]
      }
    },
    "has_point_anomaly": true,
    "subsequence_anomalies": {
      "temp_out": {
        "variable": "temp_out",
        "name": "Temp",
        "window_length": 144,
        "threshold_percentile": 95,
        "has_anomaly": true,
        "num_events": 1,
        "events": [
          {
            "start_idx": 512, "end_idx": 530, "length": 19,
            "start_time": "2026-11-23 15:20:00",
            "end_time": "2026-11-23 18:20:00",
            "duration_hours": 3.0,
            "severity": "medium"
          }
        ]
      }
    },
    "has_subsequence_anomaly": true,
    "summary": {
      "total_point_anomalies": 2,
      "total_subsequence_events": 1,
      "variables_with_point_anomalies": ["wind_speed"],
      "variables_with_subsequence_anomalies": ["temp_out"],
      "overall_status": "attention"
    }
  }
]
```

The values above only illustrate the structure.

### Station fields

| Field | Description |
|-------|-------------|
| `station_id` | Station key. |
| `analysis_type` | Always `comprehensive`. |
| `window_start`, `window_end` | First and last observation found in the window. |
| `data_count` | Number of observations in the window. |
| `timestamp` | When the station was analyzed (container clock). |
| `point_anomalies` | Per variable (`temp_out`, `out_hum`, `wind_speed`, `bar`) with at least one point anomaly. |
| `subsequence_anomalies` | Per variable that had enough data for subsequence detection. |
| `has_point_anomaly`, `has_subsequence_anomaly` | Whether anything was found. |
| `summary.overall_status` | `normal`, `attention`, `warning` or `critical`. See [Detection Methods](detection-methods.md#overall-station-status-comprehensive-mode). |
| `status` | Present only as `no_data` when the station had no observations in the window; the other fields are then empty. |

### Point anomaly records

| Field | Description |
|-------|-------------|
| `time`, `value` | The flagged observation. |
| `deviation` | Currently always `0.0`. |
| `type` | With `--spatial-verify`: `weather_event`, `critical_failure` or `warning`. Missing when the anomaly could not be verified. |
| `label`, `desc` | Human-readable label and the correlation that decided it. |
| `correlation`, `neighbor_ids` | For `critical_failure` only: median correlation and the neighbors compared. |
| `detail_data` | For `critical_failure` only: the aligned neighbor time series, written as plain text. |

`statistics` holds the parameters of the method: `mean`, `std`, `upper_bound`, `lower_bound` for `3sigma`; `median`, `mad`, `threshold` for `zscore`; `mean_residual`, `std_residual` for `arima`; `contamination` for `isolation_forest`.

### Subsequence events

| Field | Description |
|-------|-------------|
| `start_time`, `end_time` | First and last observation of the event. |
| `start_idx`, `end_idx`, `length` | Position in the station's series and length in observations. |
| `duration_hours` | `end_time − start_time` in hours. |
| `severity` | `high` if longer than 20 observations, otherwise `medium`. |

## Health report (`health/*.json`)

Written by `--health-check`.

```json
[
  {
    "station_id": "zagora",
    "analysis_period_days": 30,
    "data_completeness": 0.97,
    "total_data_points": 4190,
    "overall_status": "critical",
    "variable_reports": [
      {
        "variable": "wind_speed",
        "zero_ratio": 0.42,
        "null_ratio": 0.0,
        "variance": 3.8,
        "issues": ["High zero ratio (42.0%) - sensor may be stalled"],
        "severity": "critical"
      }
    ]
  }
]
```

| Field | Description |
|-------|-------------|
| `data_completeness` | Observations found divided by the number expected at one every 10 minutes. |
| `overall_status` | `critical` if any variable report has issues, otherwise `healthy`. |
| `variable_reports` | Currently wind speed only. |
| `status`, `message` | Present only as `no_data` when the station had no observations in the period. |

## Point-only report

Without `--comprehensive`, each station object has `station_id`, `window_start`, `window_end`, `data_count`, `anomalies` (same structure as `point_anomalies` above) and `has_anomaly`, or `status: "insufficient_data"` when fewer than 3 observations were found.
