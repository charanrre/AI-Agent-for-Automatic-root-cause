import requests
import pandas as pd
from sklearn.ensemble import IsolationForest

def fetch_metrics():
    url = "http://127.0.0.1:8000/metrics"
    response = requests.get(url)
    return response.json()

def detect_anomalies():
    data = fetch_metrics()

    if len(data) < 5:
        print("Not enough data yet...")
        return

    df = pd.DataFrame(data)

    model = IsolationForest(contamination=0.2)
    df["anomaly"] = model.fit_predict(df)

    print("Anomaly Detection Output:")
    print(df)

if __name__ == "__main__":
    detect_anomalies()