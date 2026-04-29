import os
import socket
import threading
import time
from datetime import datetime

from flask import Flask, jsonify, render_template

app = Flask(__name__)

VERSION    = os.environ.get("APP_VERSION", "v1")
START_TIME = datetime.utcnow()

PIPELINES = [
    {"name": "PostgreSQL → Elasticsearch Sync",  "status": "running",   "last_run": "2026-05-01 08:00", "records": "1,240,891"},
    {"name": "NiFi CSV Ingestion",                "status": "completed", "last_run": "2026-05-01 07:45", "records": "84,320"},
    {"name": "Airflow Daily Aggregation DAG",     "status": "running",   "last_run": "2026-05-01 08:05", "records": "512,004"},
    {"name": "Kibana Index Pattern Refresh",      "status": "pending",   "last_run": "2026-05-01 06:30", "records": "—"},
    {"name": "pgAdmin Backup Job",                "status": "completed", "last_run": "2026-04-30 23:00", "records": "2,100,445"},
]


def _uptime():
    secs = int((datetime.utcnow() - START_TIME).total_seconds())
    m, s = divmod(secs, 60)
    h, m = divmod(m, 60)
    return f"{h}h {m}m {s}s" if h else f"{m}m {s}s"


@app.route("/")
def index():
    return render_template(
        "index.html",
        pod=socket.gethostname(),
        pipelines=PIPELINES,
        timestamp=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        version=VERSION,
        uptime=_uptime(),
        running=sum(1 for p in PIPELINES if p["status"] == "running"),
        completed=sum(1 for p in PIPELINES if p["status"] == "completed"),
        pending=sum(1 for p in PIPELINES if p["status"] == "pending"),
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok", "pod": socket.gethostname(), "version": VERSION})


@app.route("/metrics")
def metrics():
    return jsonify({
        "pod":            socket.gethostname(),
        "version":        VERSION,
        "uptime_seconds": int((datetime.utcnow() - START_TIME).total_seconds()),
        "pipelines":      len(PIPELINES),
        "running":        sum(1 for p in PIPELINES if p["status"] == "running"),
        "completed":      sum(1 for p in PIPELINES if p["status"] == "completed"),
        "pending":        sum(1 for p in PIPELINES if p["status"] == "pending"),
    })


@app.route("/crash", methods=["POST"])
def crash():
    def _die():
        time.sleep(2)
        os._exit(1)
    threading.Thread(target=_die, daemon=True).start()
    return jsonify({"message": "Pod is shutting down. Kubernetes will restart it automatically."})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
