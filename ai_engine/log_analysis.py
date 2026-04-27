import requests

def fetch_logs():
    url = "http://127.0.0.1:8000/logs"
    return requests.get(url).json()

def analyze_logs():
    logs = fetch_logs()

    print("Logs Received:")
    print(logs)

    issues = []

    for log in logs:
        log_lower = log.lower()   # 🔥 IMPORTANT

        if "error" in log_lower:
            if "latency" in log_lower:
                issues.append("High Latency Issue")

    print("\nDetected Issues:")
    print(issues)

if __name__ == "__main__":
    analyze_logs()