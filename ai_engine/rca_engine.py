import requests
import pandas as pd
from sklearn.ensemble import IsolationForest

# 🔹 Fetch metrics from FastAPI (for ML model)
def fetch_metrics():
    return requests.get("http://127.0.0.1:8000/metrics").json()

# 🔹 Fetch logs
def fetch_logs():
    return requests.get("http://127.0.0.1:8000/logs").json()

# 🔥 NEW: Fetch REAL metrics from Prometheus
def fetch_metrics_from_prometheus():
    url = "http://localhost:9090/api/v1/query"

    query = "request_latency_seconds_sum / request_latency_seconds_count"

    response = requests.get(url, params={"query": query})
    data = response.json()

    try:
        value = float(data["data"]["result"][0]["value"][1])
    except:
        value = 0

    return value

# 🔥 Local LLM (Ollama)
def get_llm_explanation(prompt):
    url = "http://localhost:11434/api/generate"

    response = requests.post(url, json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": 80,
            "temperature": 0.2
        }
    })

    return response.json()["response"].strip()

# 🔹 Main RCA logic
def find_root_cause():
    metrics = fetch_metrics()
    logs = fetch_logs()
    avg_latency = fetch_metrics_from_prometheus()

    print("\n=== PROMETHEUS METRICS ===")
    print("Average Latency:", avg_latency)

    if len(metrics) < 5:
        print("Not enough data")
        return

    df = pd.DataFrame(metrics)

    # 🔥 ML Model (Anomaly Detection)
    model = IsolationForest(contamination=0.2)
    df["anomaly"] = model.fit_predict(df)

    anomalies = df[df["anomaly"] == -1]

    # 🔥 COMBINED RCA LOGIC (Advanced)
    if avg_latency > 0.6:
        root_cause = "High latency detected from Prometheus (system-wide issue)"
    elif len(anomalies) > 0:
        if any("error" in log.lower() for log in logs):
            root_cause = "High latency due to system overload or performance bottleneck"
        else:
            root_cause = "Anomaly detected but no error logs found"
    else:
        root_cause = "System operating normally"

    print("\n=== ROOT CAUSE ANALYSIS ===")
    print("Total Requests:", len(metrics))
    print("Anomalies detected:", len(anomalies))
    print("Root Cause (Combined):", root_cause)

    # 🔥 STRICT LLM PROMPT
    prompt = f"""
You are a root cause analysis engine.

STRICT RULES:
- Answer in ONLY 3 lines
- No extra text
- No bold, no explanation

Format:
Issue: <one line>
Cause: <one line>
Solution: <one line>

Data:
Avg Latency (Prometheus): {avg_latency}
Metrics: {metrics}
Logs: {logs}
Anomalies: {len(anomalies)}
"""

    # 🔥 LLM Explanation
    try:
        explanation = get_llm_explanation(prompt)

        print("\n=== LLM EXPLANATION (LOCAL - OLLAMA) ===")
        print(explanation)

    except Exception as e:
        print("\nLLM not responding. Make sure Ollama is running.")
        print("Error:", e)

# 🔹 Run
if __name__ == "__main__":
    find_root_cause()