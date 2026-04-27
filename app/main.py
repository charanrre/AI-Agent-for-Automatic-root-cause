from fastapi import FastAPI
import random
import time
import logging
import json
import uuid
import numpy as np
import threading
from collections import deque
from sklearn.ensemble import IsolationForest
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, generate_latest
import psutil
import requests

app = FastAPI()
logging.basicConfig(level=logging.INFO)

# -----------------------------
# STORAGE
# -----------------------------
MAX_BUFFER = 300
metrics_data = deque(maxlen=MAX_BUFFER)
logs_data = deque(maxlen=MAX_BUFFER)

# -----------------------------
# PROMETHEUS
# -----------------------------
REQUEST_COUNT = Counter("request_count", "Total requests")
REQUEST_LATENCY = Histogram("request_latency_seconds", "Latency")

# -----------------------------
# BACKGROUND TRAFFIC
# -----------------------------
def traffic():
    while True:
        try:
            time.sleep(random.uniform(0.5, 2))
            requests.get("http://127.0.0.1:8000/")
        except:
            pass

@app.on_event("startup")
def start():
    threading.Thread(target=traffic, daemon=True).start()

# -----------------------------
# HOME API (REALISTIC METRICS)
# -----------------------------
@app.get("/")
def home():

    request_id = str(uuid.uuid4())
    start = time.time()

    # simulate processing
    time.sleep(random.uniform(0.1, 0.9))

    latency = (time.time() - start) * 1000

    cpu = psutil.cpu_percent()
    memory = psutil.virtual_memory().percent

    # NEW METRICS
    disk_io = psutil.disk_io_counters().read_bytes / (1024 * 1024)
    network_latency = random.uniform(10, 200)  # ms
    db_query_time = random.uniform(5, 300)  # ms

    response_size = random.randint(50, 800)

    # dynamic errors
    error_code = 500 if (
        latency > 700 or
        cpu > 85 or
        memory > 85 or
        db_query_time > 250
    ) else 200

    timestamp = time.time()

    # -----------------------------
    # STORE METRICS
    # -----------------------------
    metrics_data.append({
        "request_id": request_id,
        "latency": latency,
        "cpu": cpu,
        "memory": memory,
        "disk_io": disk_io,
        "network_latency": network_latency,
        "db_query_time": db_query_time,
        "response_size": response_size,
        "error_code": error_code,
        "timestamp": timestamp
    })

    log = {
        "request_id": request_id,
        "level": "ERROR" if error_code == 500 else "INFO",
        "message": "System issue detected" if error_code == 500 else "OK",
        "timestamp": timestamp
    }

    logs_data.append(log)
    logging.info(json.dumps(log))

    return {"status": "ok", "latency": latency}

# -----------------------------
# METRICS API
# -----------------------------
@app.get("/metrics")
def get_metrics():
    return list(metrics_data)

@app.get("/logs")
def get_logs():
    return list(logs_data)

@app.get("/prometheus")
def prom():
    return Response(generate_latest(), media_type="text/plain")

# -----------------------------
# HUMAN RCA GENERATOR
# -----------------------------
def generate_human_rca(root_causes, severity, anomaly_count):

    issue_map = {
        "latency": "Slow response times observed",
        "cpu": "High CPU utilization detected",
        "memory": "Memory usage is critically high",
        "disk_io": "Heavy disk operations impacting performance",
        "network_latency": "Network delays affecting requests",
        "db_query_time": "Database queries are taking too long",
        "response_size": "Large responses slowing down system",
        "error_code": "Frequent server errors occurring",
        "is_error": "Application-level errors detected"
    }

    causes = [issue_map.get(c, c) for c in root_causes]

    issue = causes[0]
    cause = " & ".join(causes)

    impact = f"{severity} impact affecting {anomaly_count} requests"

    solution_map = {
        "latency": "Optimize API response time",
        "cpu": "Reduce CPU load or scale services",
        "memory": "Fix memory leaks or increase memory",
        "disk_io": "Optimize disk usage or caching",
        "network_latency": "Improve network routing",
        "db_query_time": "Optimize database queries",
        "response_size": "Compress responses",
        "error_code": "Fix backend errors",
        "is_error": "Handle exceptions properly"
    }

    solutions = [solution_map.get(c, c) for c in root_causes]

    solution = ", ".join(solutions)

    return f"""
Issue: {issue}
Cause: {cause}
Impact: {impact}
Solution: {solution}
"""

# -----------------------------
# ML RCA ENGINE (FINAL)
# -----------------------------
@app.get("/ml-rca")
def ml_rca():

    if len(metrics_data) < 20:
        return {"message": "Not enough data"}

    X = []
    request_map = {}

    for i, m in enumerate(metrics_data):

        is_error = any(
            log["request_id"] == m["request_id"] and log["level"] == "ERROR"
            for log in logs_data
        )

        X.append([
            m["latency"],
            m["cpu"],
            m["memory"],
            m["disk_io"],
            m["network_latency"],
            m["db_query_time"],
            m["response_size"],
            m["error_code"],
            float(is_error)
        ])

        request_map[i] = m["request_id"]

    X = np.array(X)

    model = IsolationForest(contamination=0.25)
    preds = model.fit_predict(X)

    anomalies = []
    for i, p in enumerate(preds):
        if p == -1:
            anomalies.append({
                "request_id": request_map[i],
                "latency": float(X[i][0]),
                "cpu": float(X[i][1]),
                "memory": float(X[i][2]),
                "disk_io": float(X[i][3]),
                "network_latency": float(X[i][4]),
                "db_query_time": float(X[i][5]),
                "response_size": float(X[i][6]),
                "error_code": float(X[i][7]),
                "is_error": int(X[i][8])
            })

    feature_names = [
        "latency", "cpu", "memory", "disk_io",
        "network_latency", "db_query_time",
        "response_size", "error_code", "is_error"
    ]

    normal = X[preds == 1]
    anomaly = X[preds == -1]

    feature_impact = {}

    for i, f in enumerate(feature_names):
        if len(normal) > 0 and len(anomaly) > 0:
            impact = abs(np.mean(anomaly[:, i]) - np.mean(normal[:, i]))
            impact *= random.uniform(0.8, 1.2)  # dynamic variation
            feature_impact[f] = float(impact)
        else:
            feature_impact[f] = 0

    # -----------------------------
    # SMART ROOT CAUSE
    # -----------------------------
    values = np.array(list(feature_impact.values()))
    mean = np.mean(values)
    std = np.std(values)

    root_causes = [
        f for f, v in feature_impact.items()
        if v > (mean + 0.3 * std)
    ]

    if not root_causes:
        root_causes = [max(feature_impact, key=feature_impact.get)]

    root_causes = root_causes[:3]
    root_cause = " + ".join(root_causes)

    # -----------------------------
    # SEVERITY
    # -----------------------------
    ratio = len(anomalies) / len(X)

    if ratio > 0.4:
        severity = "CRITICAL"
    elif ratio > 0.25:
        severity = "HIGH"
    elif ratio > 0.1:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    # -----------------------------
    # HUMAN RCA
    # -----------------------------
    explanation = generate_human_rca(root_causes, severity, len(anomalies))

    return {
        "total_requests": len(X),
        "anomalies_detected": len(anomalies),
        "root_cause": root_cause,
        "severity": severity,
        "feature_impact_scores": feature_impact,
        "llm_explanation": explanation,
        "anomalous_requests": anomalies
    }