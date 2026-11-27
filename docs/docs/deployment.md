# Deployment

## Docker

The component is deployed as a container image built from the `Dockerfile` in this repository. The same image serves both scheduled jobs; the job decides which mode runs. See [Automations](automations.md#dockerfile).

## Kubernetes

In DataGEMS the component is deployed to the project's Kubernetes cluster as:

| Object | Purpose |
|--------|---------|
| CronJob `anomaly-detector` | 6-hourly anomaly detection |
| CronJob `sensor-health-check` | daily sensor health check |
| ConfigMap with the runner | `run_anomaly.py` and `moma_connection.py`, mounted into the containers |
| ConfigMap with settings | non-secret settings, see [Configuration](configuration.md) |
| VaultStaticSecret | copies the credentials from Vault into a Kubernetes Secret |
| S3 volume claim | the namespace's shared S3 storage, mounted at `/s3` for the reports |

Following the DataGEMS conventions, the Kubernetes manifests are not kept in this repository. Each environment (development, production) has its own private deployment repository, maintained by the component owners and the platform team.

## Configuration

All settings are environment variables. Secrets come from Vault; the database location comes from the MoMa dataset profile. See [Configuration](configuration.md).

## Dependencies

| Dependency | Needed for |
|------------|------------|
| TimescaleDB / PostgreSQL with the NOA weather data | input observations |
| DataGEMS AAI | access token for MoMa |
| MoMa (Data Model Management) | location of the weather database |
| Vault | database credentials and AAI client secret |
| Shared S3 storage | report files |

If one of them is unavailable, the run fails and is retried; nothing is written to the database.
