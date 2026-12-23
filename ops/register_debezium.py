"""Optional PostgreSQL logical replication in the VoltGo lab network."""

import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

base = "http://connect:8083/connectors/voltgo-sessions"
config = {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "db",
    "database.port": "5432",
    "database.dbname": "voltgo",
    "database.user": os.environ["PGUSER"],
    "database.password": os.environ["PGPASSWORD"],
    "topic.prefix": "voltgo.wal",
    "table.include.list": "csms.charging_sessions",
    "plugin.name": "pgoutput",
    "publication.autocreate.mode": "filtered",
    "publication.name": "voltgo_pub",
    "slot.name": "voltgo_sessions",
    "snapshot.mode": "initial",
}
for _ in range(60):
    try:
        with urlopen("http://connect:8083/connector-plugins", timeout=5) as f:
            if any(p["class"] == config["connector.class"] for p in json.load(f)):
                break
    except URLError:
        pass
    time.sleep(2)
else:
    raise RuntimeError("Debezium is not ready")
with urlopen(
    Request(
        base + "/config",
        data=json.dumps(config).encode(),
        method="PUT",
        headers={"Content-Type": "application/json"},
    ),
    timeout=60,
) as r:
    print("Connector accepted", r.status)
for _ in range(45):
    try:
        with urlopen(base + "/status", timeout=10) as r:
            state = json.load(r)
    except HTTPError as err:
        if err.code != 404:
            raise
        # Connect can acknowledge creation before the status record is visible.
        time.sleep(2)
        continue
    except URLError:
        time.sleep(2)
        continue
    tasks = state.get("tasks", [])
    if state.get("connector", {}).get("state") == "FAILED" or any(
        t["state"] == "FAILED" for t in tasks
    ):
        raise RuntimeError("Debezium connector or task FAILED; inspect connect logs")
    if state.get("connector", {}).get("state") == "RUNNING" and tasks and all(
        t["state"] == "RUNNING" for t in tasks
    ):
        print("Capture active on voltgo.wal.csms.charging_sessions")
        break
    time.sleep(2)
else:
    raise RuntimeError("Check the connect service logs")
