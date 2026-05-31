# Coding Agent Debugger

A lightweight, zero-dependency Python toolkit for automating debugging workflows through `coral sql` commands. It executes queries, collects diagnostics, and presents results on a live dashboard.

## Project Structure

```
coding-agent-debugger/
├── agent.py          — Main Python agent; runs coral sql queries via subprocess
├── dashboard.html    — Frontend dashboard for viewing reports
├── server.py         — Stdlib HTTP server; serves the dashboard & JSON API
├── report.json       — Auto-generated report data (written by agent.py)
└── README.md         — This file
```

## Requirements

- **Python 3.10+** (standard library only — no external dependencies)
- `coral` CLI available on PATH (for live query execution)

## Quick Start

### 1. Run the Agent Directly

```bash
python agent.py
```

This executes a default set of `coral sql` queries and writes results to `report.json`.

You can also pass custom queries as arguments:

```bash
python agent.py "SELECT 1" "SHOW DATABASES"
```

### 2. Start the Dashboard Server

```bash
python server.py
```

Then open **http://127.0.0.1:8080** in your browser.

## API Endpoints

| Method | Path          | Description                              |
|--------|---------------|------------------------------------------|
| GET    | `/`           | Serves `dashboard.html`                  |
| GET    | `/api/report` | Returns the current `report.json`        |
| POST   | `/api/run`    | Triggers `agent.py` and returns the report |

## How It Works

1. **`agent.py`** spawns `coral sql <query>` via `subprocess.run`, capturing stdout, stderr, return code, and execution time.
2. Results are aggregated into a structured report and written to **`report.json`**.
3. **`server.py`** serves the dashboard and exposes a small JSON API so the frontend can fetch and trigger reports.
4. **`dashboard.html`** renders the report data with pass/fail indicators, timing charts, and error details.
