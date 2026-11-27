# Detection Methods

The detector works per station and per variable (`temp_out`, `out_hum`, `wind_speed`, `bar`). This page describes the rules as they are implemented in `anomaly_detector.py`.

## Point anomalies

A point anomaly is a single observation that falls outside the normal range of the analysis window. The method is chosen with `--temporal-method`:

| Method | Rule | Notes |
|--------|------|-------|
| `3sigma` (default) | `|x − mean| > 3 · std` over the window | Simple and fast. Assumes roughly normal values. |
| `zscore` | Modified z-score `0.6745 · (x − median) / MAD`, flagged above 3 | Uses the median absolute deviation, so a few extreme values distort it less. |
| `arima` | Residuals of an ARIMA(1,0,1) fit, flagged above 3 standard deviations | Follows trends in the series. Needs at least 20 observations. |
| `isolation_forest` | scikit-learn Isolation Forest with contamination 0.1 | Needs at least 10 observations. Flags about 10% of the values by design. |

A variable with constant values, or with fewer than 3 observations, produces no point anomalies.

## Spatial verification

With `--spatial-verify`, each point anomaly is checked against neighboring stations.

1. **Neighbors** are the stations within 100 km (haversine distance) whose elevation differs by at most 500 m.
2. The detector reads the same variable for the station and its neighbors around the anomaly time, aligns the series in time, and computes the correlation between the station and each neighbor.
3. It labels the anomaly from the median correlation:

| Condition | Label | `type` in the report |
|-----------|-------|----------------------|
| median correlation > 0.6, or any neighbor > 0.8 | Weather Event | `weather_event` |
| median correlation < 0.3 | Device Failure | `critical_failure` |
| otherwise | Suspected | `warning` |
| no neighbors, no data, or fewer than 5 aligned points | Unverified Anomaly | (no `type`) |

The idea: a storm affects all nearby stations in a similar way, while a broken sensor diverges from its neighbors.

Several stations in the NOA network have no neighbor under these rules (see [Station Network](station-network.md)). Their anomalies always stay unverified.

## Subsequence anomalies

With `--comprehensive` or `--subsequence-only`, the detector also looks for unusual stretches of time, not only single values.

1. **Window length.** If `--subseq-window` is not given, the length is estimated from the autocorrelation of the series (the strongest repeating period, between 3 and 300 points). Otherwise a default of a quarter of the series, at most 100 points, is used. The length is limited to between 4 points and a third of the series.
2. **Matrix Profile.** For every subsequence of that length, the [STUMPY](https://stumpy.readthedocs.io/) Matrix Profile gives the distance to its most similar other subsequence. Subsequences that resemble nothing else get high scores.
3. **Events.** Scores are normalized to 0–1. Points above the 95th percentile are grouped into contiguous events. An event longer than 20 points has severity `high`, otherwise `medium`.

At least 20 observations per variable are required. Because the threshold is a percentile, some events are reported in every window; the severity and the number of events matter more than their presence.

## Overall station status (comprehensive mode)

| Status | Rule |
|--------|------|
| `normal` | no point anomalies and no subsequence events |
| `critical` | more than 5 point anomalies or more than 3 subsequence events |
| `warning` | more than 2 point anomalies or more than 1 subsequence event |
| `attention` | anything else |

## Long-term sensor health

With `--health-check`, the detector analyzes the last `--days` days (30 in the scheduled job) of each station:

| Check | Threshold | Message |
|-------|-----------|---------|
| Share of zero wind speed values | > 30% | sensor may be stalled |
| Share of missing wind speed values | > 50% | high missing rate |
| Variance of wind speed | < 0.1 (when less than 90% is missing) | sensor may be stuck |

A station with any of these issues is `critical`, otherwise `healthy`. Data completeness is reported as the number of observations divided by the expected number at one observation every 10 minutes.
