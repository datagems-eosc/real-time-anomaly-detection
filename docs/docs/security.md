# Security

## Authentication

The component authenticates to other DataGEMS services, not the other way round.

- **DataGEMS AAI.** Before each run, the runner obtains an access token with the OAuth 2.0 client-credentials grant, as the AAI client `anomaly-detector` with scope `datagems`. The client secret is provided at runtime from Vault. The token is used only to read the weather dataset from MoMa.
- **Database.** The runs connect to the weather TimescaleDB database as a read-only database user. The component never writes to the database.

## Authorization

The component currently exposes no endpoint: there is no HTTP API, no user interface, and no ingress. Nobody can call it from outside the cluster.

Its reports are files on the shared DataGEMS S3 storage (see [Datastores](datastore.md)). Who may read them, through which endpoint, with which DataGEMS roles, and whether access must depend on the user's permissions on the weather dataset are still being agreed with NOA and the platform team. Until then, the reports are reachable only by services in the cluster that mount the same storage.

## Token exchange

Not used. The component calls MoMa with its own service token and does not act on behalf of a user.

## Secrets

The following values are secrets. They are stored in the DataGEMS Vault, synchronized into a Kubernetes Secret, and passed to the containers as environment variables:

| Variable | Purpose |
|----------|---------|
| `POSTGRES_USER` | read-only database user |
| `POSTGRES_PASSWORD` | its password |
| `AAI_CLIENT_SECRET` | secret of the AAI client `anomaly-detector` |

Database host, port and database name are not secrets and are not stored in Vault: they come from the MoMa dataset profile.

The runner removes the database password from everything the detector prints, including the connection string.
