# Maintenance

## Healthchecks

The component has no running service to probe. Its health is the outcome of the scheduled Jobs:

- a successful anomaly Job every 6 hours and a successful health-check Job every day;
- the modification time of `latest.json` in `anomaly/` and `health/` (see [Datastores](datastore.md)) is at most 6 hours and 24 hours old.

The runs fail on purpose when MoMa, the database or the shared storage is unavailable, so a missing or old `latest.json` points to one of them.

## Versions & Updates

- **Detector code.** Changes to `anomaly_detector.py` need a new image. Publish it and update the image tag in the deployment repository of each environment.
- **Runner.** Changes to `runner/` are deployed through the runner ConfigMap and need no new image.
- **Schedules and settings** are changed in the deployment repositories.
- **Documentation.** Publish a new docs version with the workflow described in [Automations](automations.md#documentation).

## Backups

The component keeps no state of its own. Observations are owned by the NOA ingestion pipeline. The reports live on the shared S3 storage; whether that storage is backed up is decided by the platform team. Any anomaly report can be recomputed for a past window with `--end`, as long as the observations are still in the database.

## Troubleshooting

| Symptom | What to check |
|---------|---------------|
| Job fails with a MoMa error | The AAI client secret in Vault, the dataset id, and that the dataset profile has a `dg:DatabaseConnection` with the right `contentUrl`. |
| Job fails after `PostgreSQL connect attempt 6/6` | That the host and port in the dataset profile are the ones of the current environment and reachable from the cluster. |
| Many stations `no_data` | Whether the NOA ingestion pipeline is still writing observations. |
| A station always `Unverified` | Expected for stations without neighbors; see [Station Network](station-network.md). |
| `REPORT_DIR ... is not mounted` | That the namespace's S3 volume claim exists and is mounted at `/s3`. |
