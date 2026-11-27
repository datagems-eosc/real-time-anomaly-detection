# Frequently Asked Questions (FAQ)

## Does the component change any data?

No. It reads observations with a read-only database user and only writes its own JSON reports to the shared storage.

## Why is an anomaly labeled "Unverified"?

The station has no neighbor within 100 km and 500 m elevation difference, or the neighbors had no data at that time. Without neighbors the component cannot tell a weather event from a sensor fault. See [Station Network](station-network.md).

## Why does almost every report contain subsequence events?

The subsequence threshold is the 95th percentile of each window, so the most unusual stretches are always reported. Look at their severity and at the station status rather than at their presence.

## Why is the health check only about wind speed?

Only the wind speed check is implemented so far: it catches anemometers that stall (report zero) or get stuck (report a constant). A wind direction check is prepared in the code but not used yet. The other variables are covered by the 6-hourly anomaly detection.

## How do I get the reports?

At the moment only services in the DataGEMS cluster that mount the shared storage can read them. An access endpoint and its authorization are being agreed with NOA. See [Security](security.md#authorization).

## Where does the database address come from?

From the weather dataset's profile in MoMa, at the start of every run. To move the component to another database, update the dataset profile; the deployment does not need to change.

## Known issues

- `deviation` in point anomaly records is always `0.0`.
- `detail_data` of device failures is written as plain text, not as structured JSON.
- `--end NOW` uses the container clock, while the observations carry the database timestamps; check the window in the report when comparing with other sources.
- Reports are kept without a retention limit.
