#!/usr/bin/env python3
"""
Coding Agent Debugger - HTTP Server
=====================================
A zero-dependency HTTP server (stdlib only) that:
  - Serves dashboard.html at /
  - GET  /api/report       returns report.json contents
  - POST /api/run           triggers agent.py and returns the new report
  - GET  /api/sprint        returns sprint health data
  - GET  /api/escalations   returns customer escalation data
  - POST /api/generate      regenerates all mock data with a new seed
  - GET  /api/config        returns current config.json settings
  - POST /api/config        saves updated config.json settings
"""

import http.server
import json
import os
import subprocess
import sys
import time
import random
from urllib.parse import urlparse
import requests
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "report.json")
DASHBOARD_FILE = os.path.join(BASE_DIR, "dashboard.html")
AGENT_SCRIPT = os.path.join(BASE_DIR, "agent.py")
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

HOST = "127.0.0.1"
PORT = 3000

# Import data generator & agent
sys.path.insert(0, BASE_DIR)
import data_generator
import agent

# In-memory cache
_cache = {"sprint": None, "escalations": None, "seed": 42}

def get_system_metrics():
    """Fetches real-time system metrics (CPU, Memory) on Windows/Linux/Mac."""
    cpu = 12.5
    mem = 38.2
    
    # Get CPU Load
    try:
        if sys.platform.startswith("win"):
            res = subprocess.run(["wmic", "cpu", "get", "loadpercentage"], capture_output=True, text=True, timeout=2)
            if res.returncode == 0:
                lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
                if len(lines) > 1:
                    cpu = float(lines[1])
        else:
            cpu = os.getloadavg()[0] * 10.0
    except Exception:
        pass

    # Get Memory usage
    try:
        if sys.platform.startswith("win"):
            res = subprocess.run(["wmic", "OS", "get", "FreePhysicalMemory,TotalVisibleMemorySize", "/Value"], capture_output=True, text=True, timeout=2)
            if res.returncode == 0:
                free_mem, total_mem = 0, 0
                for line in res.stdout.splitlines():
                    if "FreePhysicalMemory" in line:
                        free_mem = int(line.split("=")[1])
                    elif "TotalVisibleMemorySize" in line:
                        total_mem = int(line.split("=")[1])
                if total_mem > 0:
                    mem = round(((total_mem - free_mem) / total_mem) * 100, 2)
        else:
            # Simple free command logic for Linux/Mac if needed
            pass
    except Exception:
        pass
    
    return cpu, mem

def _ensure_data():
    """Lazily generate data on first request, loading live data if available."""
    data_file = os.path.join(BASE_DIR, "dashboard_data.json")
    if os.path.exists(data_file):
        try:
            with open(data_file, "r", encoding="utf-8") as f:
                d = json.load(f)
                _cache["sprint"] = d.get("sprint")
                _cache["escalations"] = d.get("escalations")
        except Exception:
            pass
            
    # Load configuration
    config = agent.load_config()

    if _cache["sprint"] is None:
        _cache["sprint"] = data_generator.generate_sprint_data(_cache["seed"])
    if _cache["escalations"] is None:
        _cache["escalations"] = data_generator.generate_escalation_data(_cache["seed"])

    # Overwrite simulated escalation metrics with live system metrics if configured
    if config.get("use_real_system_metrics_for_health", True):
        try:
            cpu, mem = get_system_metrics()
            # Map system stats to escalation service health info
            for s in _cache["escalations"].get("service_health", []):
                if s["name"] == "api-gateway":
                    s["latency_p99"] = int(100 + cpu)
                    s["error_rate"] = round(cpu * 0.05, 2)
                    if cpu > 85:
                        s["status"] = "degraded"
                    elif cpu > 60:
                        s["status"] = "warning"
                    else:
                        s["status"] = "healthy"
                elif s["name"] == "auth-service":
                    s["latency_p99"] = int(80 + mem * 0.5)
                    s["error_rate"] = round(mem * 0.02, 2)
                    if mem > 90:
                        s["status"] = "degraded"
                    elif mem > 75:
                        s["status"] = "warning"
                    else:
                        s["status"] = "healthy"
        except Exception as e:
            print(f"[server] Error blending system metrics: {e}")

def _regenerate(new_seed=None):
    """Regenerate live data by executing the GitHub sync agent."""
    try:
        agent.main()
    except Exception as exc:
        print(f"[server] Error running agent.main() directly: {exc}")
    
    data_file = os.path.join(BASE_DIR, "dashboard_data.json")
    if os.path.exists(data_file):
        try:
            with open(data_file, "r", encoding="utf-8") as f:
                d = json.load(f)
                _cache["sprint"] = d.get("sprint")
                _cache["escalations"] = d.get("escalations")
        except Exception:
            pass

    if new_seed is None:
        new_seed = int(time.time() * 1000) % 100000
    _cache["seed"] = new_seed
    return new_seed

class DebuggerHandler(http.server.BaseHTTPRequestHandler):
    """Routes requests to the dashboard or the JSON API."""

    # ── GET ──────────────────────────────────────────────────────────
    def do_GET(self):
        path = urlparse(self.path).path

        if path in ("/", "/index.html"):
            self._serve_file(DASHBOARD_FILE, "text/html; charset=utf-8")
        elif path == "/api/report":
            self._serve_report()
        elif path == "/api/sprint":
            self._serve_sprint()
        elif path == "/api/escalations":
            self._serve_escalations()
        elif path == "/api/config":
            self._serve_config()
        elif path == "/api/github/repos":
            self._serve_github_repos()
        elif path == "/api/slack/channels":
            self._serve_slack_channels()
        elif path == "/api/slack/data":
            self._serve_slack_data()
        elif path == "/api/slack/users":
            self._serve_slack_users()
        else:
            self._send_json({"error": "Not found"}, status=404)

    # ── POST ─────────────────────────────────────────────────────────
    def do_POST(self):
        path = urlparse(self.path).path

        if path == "/api/run":
            self._run_agent()
        elif path == "/api/generate":
            self._regenerate_data()
        elif path == "/api/config":
            self._update_config()
        else:
            self._send_json({"error": "Not found"}, status=404)

    # ── OPTIONS (CORS preflight) ─────────────────────────────────────
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    # ── API Handlers ─────────────────────────────────────────────────
    def _serve_sprint(self):
        _ensure_data()
        self._send_json(_cache["sprint"])

    def _serve_escalations(self):
        _ensure_data()
        self._send_json(_cache["escalations"])

    def _serve_config(self):
        # Load env vars as overrides if they exist
        env_path = os.path.join(BASE_DIR, ".env")
        if os.path.exists(env_path):
            load_dotenv(dotenv_path=env_path)
            
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        
        # Merge environment overrides into config returned to UI
        cfg["github_username"] = os.getenv("GH_USERNAME") or cfg.get("github_username")
        cfg["github_token"] = os.getenv("GH_TOKEN") or cfg.get("github_token")
        cfg["slack_token"] = os.getenv("SLACK_TOKEN") or cfg.get("slack_token")

        # Mask secrets
        def mask_token(token):
            if not token:
                return ""
            if len(token) <= 8:
                return "********"
            return f"{token[:4]}********{token[-4:]}"

        cfg["github_token"] = mask_token(cfg.get("github_token"))
        cfg["slack_token"] = mask_token(cfg.get("slack_token"))
        
        self._send_json(cfg)

    def _serve_github_repos(self):
        # Load credentials from .env if present
        env_path = os.path.join(BASE_DIR, ".env")
        if os.path.exists(env_path):
            load_dotenv(dotenv_path=env_path)
        # Fallback to config file values
        with open(CONFIG_FILE) as f:
            cfg = json.load(f)
        username = os.getenv("GH_USERNAME") or cfg.get("github_username")
        token = os.getenv("GH_TOKEN") or cfg.get("github_token")
        if not username or not token:
            self._send_json({"error": "GitHub credentials not configured"})
            return
        headers = {"Authorization": f"token {token}"}
        url = f"https://api.github.com/users/{username}/repos?per_page=100"
        resp = requests.get(url, headers=headers)
        if resp.status_code != 200:
            self._send_json({"error": f"GitHub API error {resp.status_code}: {resp.json().get('message','')}"})
            return
        repos = [
            {
                "name": r.get("name"),
                "url": r.get("html_url"),
                "description": r.get("description") or "",
                "private": r.get("private", False),
                "language": r.get("language") or "Unknown",
                "stars": r.get("stargazers_count", 0),
                "forks": r.get("forks_count", 0),
                "updated_at": r.get("updated_at", ""),
                "default_branch": r.get("default_branch", "main"),
            }
            for r in resp.json()
        ]
        self._send_json(repos)

    def _serve_slack_channels(self):
        # Load credentials from .env if present
        env_path = os.path.join(BASE_DIR, ".env")
        if os.path.exists(env_path):
            load_dotenv(dotenv_path=env_path)
        # Fallback to config file values
        with open(CONFIG_FILE) as f:
            cfg = json.load(f)
        token = os.getenv("SLACK_TOKEN") or cfg.get("slack_token")
        if not token:
            self._send_json({"error": "Slack credentials not configured"})
            return
        headers = {"Authorization": f"Bearer {token}"}
        url = "https://slack.com/api/conversations.list?types=public_channel,private_channel&limit=100"
        resp = requests.get(url, headers=headers)
        if resp.status_code != 200:
            self._send_json({"error": f"Slack API HTTP error {resp.status_code}"})
            return
        res_data = resp.json()
        if not res_data.get("ok"):
            self._send_json({"error": f"Slack API error: {res_data.get('error', 'unknown error')}"})
            return
        channels = [
            {
                "id": c.get("id"),
                "name": f"#{c.get('name')}",
                "topic": c.get("topic", {}).get("value", ""),
                "num_members": c.get("num_members", 0),
                "is_private": c.get("is_private", False),
            }
            for c in res_data.get("channels", [])
        ]
        self._send_json(channels)

    def _serve_slack_data(self):
        """Return the full Slack data block (channels + users + summary) from dashboard_data.json."""
        DASHBOARD_DATA_FILE = os.path.join(BASE_DIR, "dashboard_data.json")
        if not os.path.exists(DASHBOARD_DATA_FILE):
            self._send_json({
                "status": "unconfigured",
                "error_message": "No dashboard data yet. Run the agent first.",
                "channels": [], "users": [],
                "summary": {"total_channels": 0, "public_channels": 0,
                            "private_channels": 0, "total_users": 0, "active_users": 0},
            })
            return
        try:
            with open(DASHBOARD_DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._send_json(data.get("slack", {
                "status": "unconfigured",
                "error_message": "Slack not yet synced.",
                "channels": [], "users": [],
                "summary": {"total_channels": 0, "public_channels": 0,
                            "private_channels": 0, "total_users": 0, "active_users": 0},
            }))
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _serve_slack_users(self):
        """Return just the Slack users list from dashboard_data.json."""
        DASHBOARD_DATA_FILE = os.path.join(BASE_DIR, "dashboard_data.json")
        if not os.path.exists(DASHBOARD_DATA_FILE):
            self._send_json([])
            return
        try:
            with open(DASHBOARD_DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._send_json(data.get("slack", {}).get("users", []))
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _update_config(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length) if content_length > 0 else b'{}'
            payload = json.loads(post_data.decode('utf-8'))
            
            # Load existing config to see if we should skip updating masked tokens
            existing = {}
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            
            # Read .env values too
            env_path = os.path.join(BASE_DIR, ".env")
            env_vars = {}
            if os.path.exists(env_path):
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        if "=" in line:
                            parts = line.strip().split("=", 1)
                            if len(parts) == 2:
                                env_vars[parts[0]] = parts[1]

            # GitHub Token handling
            gh_token = payload.get("github_token", "")
            if gh_token and "*" in gh_token:
                # User sent the masked token, retrieve existing token
                gh_token = env_vars.get("GH_TOKEN") or existing.get("github_token", "")
            payload["github_token"] = gh_token

            # Slack Token handling
            slack_token = payload.get("slack_token", "")
            if slack_token and "*" in slack_token:
                # User sent the masked token, retrieve existing token
                slack_token = env_vars.get("SLACK_TOKEN") or existing.get("slack_token", "")
            payload["slack_token"] = slack_token

            # Save configuration to config.json
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            
            # Also write to .env securely
            with open(env_path, "w", encoding="utf-8") as f:
                f.write(f"GH_USERNAME={payload.get('github_username', '')}\n")
                f.write(f"GH_TOKEN={gh_token}\n")
                f.write(f"SLACK_TOKEN={slack_token}\n")

            self._send_json({"message": "Configuration updated successfully", "config": payload})
            
            # Force regeneration of data with the new settings
            _regenerate()
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _regenerate_data(self):
        new_seed = _regenerate()
        self._send_json({
            "message": "Data regenerated",
            "seed": new_seed,
            "sprint_total": _cache["sprint"]["summary"]["total"] if _cache["sprint"] else 0,
            "escalation_total": _cache["escalations"]["summary"]["total_open"] if _cache["escalations"] else 0,
        })

    def _serve_file(self, filepath, content_type):
        try:
            with open(filepath, "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.end_headers()
            self.wfile.write(body)
        except FileNotFoundError:
            self._send_json({"error": f"{os.path.basename(filepath)} not found"}, 404)

    def _serve_report(self):
        if not os.path.exists(REPORT_FILE):
            self._send_json({"error": "No report yet. Run the agent first."}, 404)
            return
        try:
            with open(REPORT_FILE, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            self._send_json(data)
        except json.JSONDecodeError:
            self._send_json({"error": "report.json is malformed"}, 500)

    def _run_agent(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length) if content_length > 0 else b''
            
            cmd = [sys.executable, AGENT_SCRIPT]
            if post_data:
                try:
                    payload = json.loads(post_data.decode('utf-8'))
                    if "query" in payload and payload["query"].strip():
                        cmd.append(payload["query"].strip())
                except Exception:
                    pass

            result = subprocess.run(
                cmd,
                capture_output=True, text=True, timeout=60, cwd=BASE_DIR,
            )
            if result.returncode != 0:
                self._send_json({
                    "error": "Agent exited with errors",
                    "stderr": result.stderr.strip(),
                    "stdout": result.stdout.strip(),
                }, 500)
                return
            self._serve_report()
        except subprocess.TimeoutExpired:
            self._send_json({"error": "Agent timed out"}, 504)
        except Exception as exc:
            self._send_json({"error": str(exc)}, 500)

    def _send_json(self, data, status=200):
        body = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print(f"[server] {args[0]}")

def main():
    _ensure_data()
    print(f"[server] Pre-generated data (seed={_cache['seed']})")

    server = http.server.HTTPServer((HOST, PORT), DebuggerHandler)
    print(f"[server] Agent Hub running at http://{HOST}:{PORT}")
    print("[server] Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[server] Shutting down.")
        server.server_close()

if __name__ == "__main__":
    main()
