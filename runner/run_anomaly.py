"""
Runner for the anomaly detection CronJobs.

Wraps anomaly_detector.py from the image and adds what the cluster needs:
  - PostgreSQL connection retries and password redaction in the logs.
  - Database host, port and name read from the MoMa dataset profile
    (only the credentials come from Vault).
  - Reports written to the shared S3 volume instead of the container's /tmp.

Report storage (set REPORT_DIR to enable it):
  REPORT_DIR/<MOMA_DATASET_ID>/<kind>/<UTC timestamp>.json
  REPORT_DIR/<MOMA_DATASET_ID>/<kind>/latest.json
where <kind> is "health" for --health-check runs and "anomaly" otherwise.
REPORT_DIR must be on a mounted volume: if its parent directory is missing,
the job fails instead of writing the report to the container filesystem.
"""

import importlib
import os
import shutil
import sys
import time
from datetime import datetime, timezone

password = os.environ.get("POSTGRES_PASSWORD", "")

def redact(value):
    text = str(value)
    if password:
        text = text.replace(password, "***")
    return text

def safe_print(*args, **kwargs):
    print(*(redact(arg) for arg in args), **kwargs)

try:
    import psycopg2

    original_connect = psycopg2.connect

    def connect_with_retry(*args, **kwargs):
        kwargs.setdefault("connect_timeout", int(os.environ.get("PGCONNECT_TIMEOUT", "10")))
        attempts = int(os.environ.get("PGCONNECT_RETRIES", "6"))
        delay = float(os.environ.get("PGCONNECT_RETRY_DELAY", "5"))

        for attempt in range(1, attempts + 1):
            try:
                return original_connect(*args, **kwargs)
            except psycopg2.OperationalError as exc:
                safe_print(
                    f"PostgreSQL connect attempt {attempt}/{attempts} failed: {redact(exc)}",
                    flush=True,
                )
                if attempt == attempts:
                    raise
                time.sleep(delay)

    psycopg2.connect = connect_with_retry
except ImportError:
    pass

# Database coordinates come from the MoMa dataset profile, not from Vault.
# Resolve them here and expose them through the variables the scripts already
# read, so the lookup works with any image tag.
import moma_connection

if moma_connection.moma_configured():
    try:
        conn = moma_connection.resolve_connection()
    except moma_connection.MomaConnectionError as exc:
        raise SystemExit(f"Could not resolve the database connection from MoMa: {redact(exc)}")
    os.environ["POSTGRES_TIMESCALE_HOST"] = conn["host"]
    os.environ["POSTGRES_TIMESCALE_PORT"] = conn["port"]
    os.environ["POSTGRES_DB"] = conn["database"]

# Without a database host the scripts silently fall back to a local SQLite file
# that does not exist in the cluster; fail instead of reporting an empty run.
if os.environ.get("REQUIRE_POSTGRES", "").lower() in ("1", "true", "yes"):
    missing = [v for v in ("POSTGRES_TIMESCALE_HOST", "POSTGRES_USER", "POSTGRES_PASSWORD")
               if not os.environ.get(v)]
    if missing:
        raise SystemExit(f"REQUIRE_POSTGRES is set but {', '.join(missing)} is missing.")

if len(sys.argv) < 2:
    raise SystemExit("usage: run_anomaly.py <script> [args...]")


def prepare_report_path(args):
    """Point --output-json at a new file under REPORT_DIR. Returns (path, dir) or (None, None)."""
    report_root = os.environ.get("REPORT_DIR")
    if not report_root:
        return None, None
    mount = os.path.dirname(report_root.rstrip("/")) or "/"
    if not os.path.isdir(mount):
        raise SystemExit(f"REPORT_DIR is {report_root} but {mount} is not mounted.")

    kind = "health" if "--health-check" in args else "anomaly"
    dataset = os.environ.get("MOMA_DATASET_ID") or "unknown-dataset"
    report_dir = os.path.join(report_root, dataset, kind)
    os.makedirs(report_dir, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(report_dir, f"{stamp}.json")

    if "--output-json" in args:
        args[args.index("--output-json") + 1] = path
    else:
        args.extend(["--output-json", path])
    return path, report_dir


target = sys.argv[1]
sys.argv = sys.argv[1:]
report_path, report_dir = prepare_report_path(sys.argv)

sys.path.insert(0, os.getcwd())
module_name = os.path.splitext(os.path.basename(target))[0]
module = importlib.import_module(module_name)
module.print = safe_print

exit_code = 0
try:
    module.main()
except SystemExit as exc:
    exit_code = exc.code

if report_path:
    if exit_code in (None, 0) and os.path.isfile(report_path):
        shutil.copyfile(report_path, os.path.join(report_dir, "latest.json"))
        print(f"Report stored at {report_path} (and latest.json)", flush=True)
    elif exit_code in (None, 0):
        raise SystemExit(f"The run finished but wrote no report at {report_path}.")

sys.exit(exit_code)
