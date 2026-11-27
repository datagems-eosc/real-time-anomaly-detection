# Examples

All examples assume the database is configured as described in [Parameters](parameters.md#database-selection) and are run from the repository root.

## The scheduled anomaly run

Last 7 days, point and subsequence anomalies, with spatial verification:

```bash
python anomaly_detector.py --end NOW --window 168 --comprehensive --spatial-verify \
    --output-json anomaly.json
```

The console shows a summary per station; `anomaly.json` holds the full results.

## The scheduled health check

```bash
python anomaly_detector.py --health-check --days 30 --output-json health.json
```

## One station, a past time window

```bash
python anomaly_detector.py --station dodoni \
    --end "2026-11-21 06:00:00" --window 24 --spatial-verify
```

## Compare point anomaly methods

```bash
for m in 3sigma zscore arima isolation_forest; do
    python anomaly_detector.py --end NOW --window 24 --temporal-method $m \
        --output-json points_$m.json
done
```

## Only subsequence anomalies, fixed window length

```bash
python anomaly_detector.py --end NOW --window 168 --subsequence-only --subseq-window 36
```

With observations every 10 minutes, 36 observations are 6 hours.

## Interactive map of the results

```bash
python visualize_anomalies.py --end NOW --window 168 --comprehensive --output anomaly_map.html
```

Open `anomaly_map.html` in a browser: stations with anomalies are red, and clicking a station shows its time series with the anomalies marked.

## Reading a report

Stations whose status is not `normal`, and the device failures among their point anomalies:

```python
import json

with open("anomaly.json") as f:
    stations = json.load(f)

for s in stations:
    status = s.get("summary", {}).get("overall_status", s.get("status"))
    if status == "normal":
        continue
    print(s["station_id"], status)
    for var, info in s.get("point_anomalies", {}).items():
        for rec in info["anomaly_records"]:
            if rec.get("type") == "critical_failure":
                print("   device failure:", var, rec["time"], rec["value"])
```

## Interpreting labels

Typical cases:

- Several stations around Volos flag a temperature drop at the same time, and the anomalies are labeled **Weather Event**: a real weather change, not a fault.
- One station flags wind speed values while its neighbors stay calm, labeled **Device Failure**: check the sensor.
- A station in Crete flags a value and it stays **Unverified**: it has no neighbor within 100 km, so only the temporal analysis applies.
- The daily health check reports wind speed `zero_ratio` above 30% for weeks: the anemometer is probably stalled even if no single value looks anomalous.
