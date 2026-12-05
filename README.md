# AI Agent for Automatic Root Cause Analysis (RCA)

An automated incident investigation and anomaly-monitoring application that ingests system telemetry, detects abnormal behavior, ranks feature impact, and generates structured root-cause explanations to speed up incident triage.

## Key Capabilities

* **Real-Time Anomaly Detection:** Tracks request-level telemetry (`latency`, `cpu`, `memory`, `response_size`, and `error_code`) to flag outliers and compute anomaly scores.
* **Feature Impact Attribution:** Ranks signal contributions across system metrics so root-cause hypotheses remain tied to observed telemetry.
* **LLM Root Cause Explanation:** Summarizes detected anomalies into an **Issue -> Cause -> Solution** breakdown for faster debugging.
* **Interactive Monitoring Dashboard:** Built with Streamlit with auto-refresh controls, time-series anomaly plots, and drill-down tables for high-latency and error (`500`) requests.

## Tech Stack

* **Language & App UI:** Python, Streamlit
* **AI & Orchestration:** LLM reasoning / agentic workflow (`LangChain` / local & cloud model integration)
* **Data & Analytics:** Pandas, NumPy, feature attribution & anomaly scoring

## Dashboard Preview

1. **Overview & LLM Explanation:** High-level system status (`CRITICAL: System unstable!`), primary root cause (`memory`), anomaly/request counters, and structured Issue / Cause / Solution guidance.
2. **Feature Impact Analysis:** Bar chart comparing relative signal impact across `cpu`, `error_code`, `is_error`, `latency`, `memory`, and `response_size`.
3. **System Metrics with Anomalies:** Time-series trend view separating normal request behavior from detected anomalies.
4. **Anomaly Breakdown:** Request-level table (`request_id`, latency, CPU, memory, response size, status code, error flag, and anomaly score) plus high-latency filtering.

## Project Structure

```text
AI-Agent-for-Automatic-root-cause/
├── app.py              # Streamlit dashboard and real-time monitoring view
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
