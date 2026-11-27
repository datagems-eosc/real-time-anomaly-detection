# Configuration

## Configuration files

There are no configuration files. Everything is set through environment variables and command-line [parameters](parameters.md).

## Environment Overrides

### Database location (MoMa)

| Variable | Description |
|----------|-------------|
| `MOMA_API_URL` | Base URL of the MoMa (Data Model Management) service, without a trailing slash. |
| `MOMA_DATASET_ID` | MoMa id of the weather dataset. Also names the report folder. |
| `AAI_TOKEN_URL` | Token endpoint of the DataGEMS AAI realm. |
| `AAI_CLIENT_ID` | AAI client of this component, `anomaly-detector`. |
| `AAI_SCOPE` | Token scope, default `datagems`. |
| `MOMA_TOKEN` | A fixed bearer token, used only when the `AAI_*` variables are not set (local tests). |

When `MOMA_API_URL` and `MOMA_DATASET_ID` are both set, the runner reads the dataset from MoMa and sets `POSTGRES_TIMESCALE_HOST`, `POSTGRES_TIMESCALE_PORT` and `POSTGRES_DB` from its `dg:DatabaseConnection` node. When they are not set, those three variables are used as given (local development).

### Database connection

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_TIMESCALE_HOST` | none | Database host. Set by the runner from MoMa in the cluster. |
| `POSTGRES_TIMESCALE_PORT` | `5432` | Database port. Set by the runner from MoMa in the cluster. |
| `POSTGRES_DB` | `ds_weather_stream` | Database name. Set by the runner from MoMa in the cluster. |
| `REQUIRE_POSTGRES` | off | `true` makes the run fail when no PostgreSQL host or credentials are configured, instead of falling back to a local SQLite file. Set in the cluster. |
| `PGCONNECT_TIMEOUT` | `10` | Seconds per connection attempt. |
| `PGCONNECT_RETRIES` | `6` | Connection attempts before the run fails. |
| `PGCONNECT_RETRY_DELAY` | `5` | Seconds between attempts. |

### Reports

| Variable | Default | Description |
|----------|---------|-------------|
| `REPORT_DIR` | none | Folder for the reports on the shared storage, `/s3/anomaly-detection` in the cluster. Its parent folder must be a mounted volume. When not set, the report goes to the `--output-json` path. See [Datastores](datastore.md#output-json-reports-shared-s3-storage). |

## Secrets

Provided from Vault through a Kubernetes Secret; never put them in a ConfigMap or in this repository.

| Variable | Description |
|----------|-------------|
| `POSTGRES_USER` | read-only database user |
| `POSTGRES_PASSWORD` | its password |
| `AAI_CLIENT_SECRET` | secret of the AAI client |
