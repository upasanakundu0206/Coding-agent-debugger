#!/usr/bin/env python3
"""
Data Generator — Realistic mock data for Sprint Health & Customer Escalation views.
Uses only Python stdlib. Seeded random for reproducibility.
"""

import json
import os
import random
from datetime import datetime, timezone, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "dashboard_data.json")
REPORT_FILE = os.path.join(BASE_DIR, "report.json")

# ── Pools of realistic data ─────────────────────────────────────────────────

DEVELOPERS = [
    {"name": "Sarah Chen",      "initials": "SC", "color": "#7c6aef"},
    {"name": "Marcus Johnson",  "initials": "MJ", "color": "#3fb950"},
    {"name": "Priya Patel",     "initials": "PP", "color": "#58a6ff"},
    {"name": "Alex Kim",        "initials": "AK", "color": "#f85149"},
    {"name": "Jordan Rivera",   "initials": "JR", "color": "#d29922"},
    {"name": "Maya Tanaka",     "initials": "MT", "color": "#e3823a"},
    {"name": "Ethan Brooks",    "initials": "EB", "color": "#bc8cff"},
    {"name": "Lena Okafor",     "initials": "LO", "color": "#39d353"},
    {"name": "Ryan Mitchell",   "initials": "RM", "color": "#f778ba"},
    {"name": "Sofia Garcia",    "initials": "SG", "color": "#79c0ff"},
]

REPOS = ["api-gateway", "web-app", "mobile-sdk", "payments-core", "search-engine",
         "auth-service", "notification-hub", "data-pipeline", "admin-panel", "infra-terraform"]

CHANNELS = ["#eng-backend", "#eng-frontend", "#eng-platform", "#incidents",
            "#deploy-notifications", "#code-review", "#eng-mobile", "#oncall"]

ISSUE_POOL = [
    {"title": "Auth token refresh fails silently on mobile clients", "labels": ["auth", "mobile", "P0"], "repo": "mobile-sdk"},
    {"title": "Payment webhook retry logic drops events after 3rd attempt", "labels": ["payments", "webhooks", "P0"], "repo": "payments-core"},
    {"title": "Search indexer OOM on documents larger than 50MB", "labels": ["search", "memory", "P1"], "repo": "search-engine"},
    {"title": "Dashboard latency P99 spiked after Redis migration", "labels": ["performance", "redis", "P1"], "repo": "web-app"},
    {"title": "CORS preflight fails for new API v3 endpoints", "labels": ["api", "cors", "P1"], "repo": "api-gateway"},
    {"title": "User session not invalidated after password change", "labels": ["auth", "security", "P0"], "repo": "auth-service"},
    {"title": "Rate limiter bypassed via API key rotation exploit", "labels": ["security", "rate-limit", "P0"], "repo": "api-gateway"},
    {"title": "Slack notification delivery delayed by 5+ minutes", "labels": ["notifications", "latency", "P2"], "repo": "notification-hub"},
    {"title": "CSV export crashes on datasets with unicode emojis", "labels": ["export", "encoding", "P2"], "repo": "web-app"},
    {"title": "GraphQL N+1 query in team members resolver", "labels": ["graphql", "performance", "P1"], "repo": "api-gateway"},
    {"title": "K8s pod autoscaler not scaling down after traffic drop", "labels": ["infra", "k8s", "P2"], "repo": "infra-terraform"},
    {"title": "Stripe webhook signature verification fails in staging", "labels": ["payments", "staging", "P1"], "repo": "payments-core"},
    {"title": "Dark mode toggle state lost on page reload", "labels": ["ui", "state", "P3"], "repo": "web-app"},
    {"title": "Email template rendering broken in Outlook 365", "labels": ["email", "compatibility", "P2"], "repo": "notification-hub"},
    {"title": "SSO SAML assertion parser rejects valid IdP responses", "labels": ["sso", "auth", "P1"], "repo": "auth-service"},
    {"title": "Database connection pool exhaustion under load", "labels": ["database", "performance", "P0"], "repo": "data-pipeline"},
    {"title": "File upload progress bar stuck at 99% indefinitely", "labels": ["upload", "ui", "P2"], "repo": "web-app"},
    {"title": "Audit log missing entries for bulk delete operations", "labels": ["audit", "compliance", "P1"], "repo": "api-gateway"},
]

PR_TITLES = {
    "Auth token refresh fails silently on mobile clients": "fix: handle expired refresh tokens in mobile SDK",
    "Payment webhook retry logic drops events after 3rd attempt": "fix: implement exponential backoff for webhook retries",
    "Search indexer OOM on documents larger than 50MB": "perf: stream large documents through indexer pipeline",
    "Dashboard latency P99 spiked after Redis migration": "fix: switch to Redis cluster connection pooling",
    "CORS preflight fails for new API v3 endpoints": "fix: add CORS config for /api/v3/* routes",
    "User session not invalidated after password change": "security: invalidate all sessions on credential change",
    "Rate limiter bypassed via API key rotation exploit": "security: bind rate limits to org ID, not API key",
    "Slack notification delivery delayed by 5+ minutes": "perf: batch Slack API calls with async queue",
    "CSV export crashes on datasets with unicode emojis": "fix: normalize unicode before CSV serialization",
    "GraphQL N+1 query in team members resolver": "perf: add dataloader for team members resolver",
    "K8s pod autoscaler not scaling down after traffic drop": "fix: adjust HPA cooldown period to 5 minutes",
    "Stripe webhook signature verification fails in staging": "fix: use correct Stripe signing secret per environment",
    "Dark mode toggle state lost on page reload": "fix: persist theme preference to localStorage",
    "Email template rendering broken in Outlook 365": "fix: replace flex layout with table-based email template",
    "SSO SAML assertion parser rejects valid IdP responses": "fix: relax XML canonicalization in SAML parser",
    "Database connection pool exhaustion under load": "fix: increase pool size and add connection timeout",
    "File upload progress bar stuck at 99% indefinitely": "fix: emit final progress event on upload complete",
    "Audit log missing entries for bulk delete operations": "fix: wrap bulk deletes in audited transaction",
}

BLOCKER_POOL = [
    "Waiting on security review from @mike",
    "CI failing on token-refresh-test flaky on ARM runner",
    "Needs design sign-off on error state UI",
    "Blocked by upstream API freeze until May 30",
    "Requires staging environment redeployment",
    "Waiting on legal review for data retention policy",
    "Depends on ENG-1038 (database migration) to merge first",
    "Load test results pending from QA team",
]

DOC_POOL = [
    {"title": "Auth Token Flow v2 RFC", "space": "Engineering"},
    {"title": "Payment Retry Strategy Design Doc", "space": "Architecture"},
    {"title": "Search Indexer Memory Budget Analysis", "space": "Engineering"},
    {"title": "Redis Migration Runbook", "space": "Platform"},
    {"title": "API v3 CORS Policy Reference", "space": "Engineering"},
    {"title": "Session Invalidation Security Audit", "space": "Security"},
    {"title": "Rate Limiting Architecture Overview", "space": "Architecture"},
    {"title": "Notification Pipeline SLA Requirements", "space": "Product"},
    {"title": "GraphQL Performance Best Practices", "space": "Engineering"},
    {"title": "Kubernetes Autoscaling Tuning Guide", "space": "Platform"},
]

SLACK_PREVIEWS = [
    "This is blocking the v2.3 release, we need security review before merging",
    "Can someone check if this is related to the outage yesterday?",
    "I reproduced this locally, looks like a race condition in the retry loop",
    "FYI the staging environment is having the same issue after latest deploy",
    "Urgent: three enterprise customers reported this in the last hour",
    "Checked the logs, connection pool is saturated during peak hours",
    "The fix is ready but CI is failing on an unrelated test, need help unblocking",
    "This should be a quick fix once we get the API spec updated",
    "Pair programming session at 2pm to debug this, anyone want to join?",
    "Root cause identified: not handling the edge case when token expires mid-request",
]

CUSTOMERS = [
    {"name": "Acme Corp",           "tier": "enterprise", "mrr": 48000, "logo_initials": "AC", "color": "#7c6aef"},
    {"name": "TechFlow Inc",        "tier": "enterprise", "mrr": 36000, "logo_initials": "TF", "color": "#58a6ff"},
    {"name": "NovaStar Health",     "tier": "enterprise", "mrr": 62000, "logo_initials": "NH", "color": "#3fb950"},
    {"name": "DataPrime Analytics", "tier": "business",   "mrr": 12000, "logo_initials": "DA", "color": "#d29922"},
    {"name": "CloudNine Studios",   "tier": "business",   "mrr": 8500,  "logo_initials": "CN", "color": "#e3823a"},
    {"name": "Meridian Finance",    "tier": "enterprise", "mrr": 54000, "logo_initials": "MF", "color": "#f85149"},
    {"name": "PixelForge Labs",     "tier": "starter",    "mrr": 2400,  "logo_initials": "PF", "color": "#bc8cff"},
    {"name": "Quantum Retail",      "tier": "business",   "mrr": 15000, "logo_initials": "QR", "color": "#f778ba"},
]

ESCALATION_POOL = [
    {
        "subject": "Payment processing timeout during peak checkout hours",
        "severity": "critical",
        "error_type": "TimeoutError",
        "error_msg": "Connection to payment gateway timed out after 30000ms",
        "stack": "payments.gateway.process()\n  > stripe.charges.create()\n  > http.client.request()\n  > TimeoutError: 30000ms exceeded",
        "services": ["payment-service", "api-gateway"],
        "channel": "#incidents",
        "team": "Payments",
    },
    {
        "subject": "Authentication failures spike, users locked out of accounts",
        "severity": "critical",
        "error_type": "AuthenticationError",
        "error_msg": "JWT validation failed: signature mismatch after key rotation",
        "stack": "auth.middleware.validate()\n  > jwt.decode(token, key)\n  > InvalidSignatureError\n  > Returns 401 Unauthorized",
        "services": ["auth-service", "api-gateway"],
        "channel": "#incidents",
        "team": "Auth",
    },
    {
        "subject": "Data sync between CRM and billing system out of date by 12 hours",
        "severity": "high",
        "error_type": "SyncError",
        "error_msg": "ETL pipeline stalled: source cursor checkpoint not advancing",
        "stack": "pipeline.sync.run()\n  > cursor.advance()\n  > StaleCheckpointError: last update 12h ago\n  > Pipeline halted",
        "services": ["data-pipeline", "api-gateway"],
        "channel": "#eng-platform",
        "team": "Data",
    },
    {
        "subject": "Search results returning stale data, index 6 hours behind",
        "severity": "high",
        "error_type": "IndexLagError",
        "error_msg": "Search index replication lag exceeds SLA threshold (max 1h, actual 6h)",
        "stack": "search.indexer.replicate()\n  > elastic.bulk_index()\n  > BulkIndexError: 342 documents failed\n  > Replication halted",
        "services": ["search-service", "data-pipeline"],
        "channel": "#eng-backend",
        "team": "Search",
    },
    {
        "subject": "Webhook delivery failures causing missed order notifications",
        "severity": "high",
        "error_type": "WebhookDeliveryError",
        "error_msg": "HTTP 503 from customer endpoint after 3 retry attempts",
        "stack": "webhooks.deliver()\n  > http.post(endpoint, payload)\n  > RetryExhaustedError: 3/3 attempts failed\n  > Event dropped",
        "services": ["notification-service", "api-gateway"],
        "channel": "#eng-backend",
        "team": "Integrations",
    },
    {
        "subject": "PDF report generation failing for accounts with >1000 transactions",
        "severity": "medium",
        "error_type": "MemoryError",
        "error_msg": "Worker process killed: RSS exceeded 2GB limit during PDF render",
        "stack": "reports.generate_pdf()\n  > render.build_pages(transactions)\n  > MemoryError: RSS 2.1GB > limit 2.0GB\n  > Worker OOMKilled",
        "services": ["file-service", "api-gateway"],
        "channel": "#eng-backend",
        "team": "Reports",
    },
    {
        "subject": "Feature request: bulk export of audit logs in CSV format",
        "severity": "low",
        "error_type": None,
        "error_msg": None,
        "stack": None,
        "services": [],
        "channel": "#product-feedback",
        "team": "Platform",
    },
]

SERVICES = [
    {"name": "api-gateway",          "base_uptime": 99.98, "base_p50": 45,  "base_p99": 120,  "base_err": 0.10, "base_rps": 2400000},
    {"name": "payment-service",      "base_uptime": 97.20, "base_p50": 890, "base_p99": 4200, "base_err": 8.20, "base_rps": 180000},
    {"name": "auth-service",         "base_uptime": 99.95, "base_p50": 32,  "base_p99": 95,   "base_err": 0.05, "base_rps": 5100000},
    {"name": "search-service",       "base_uptime": 99.91, "base_p50": 120, "base_p99": 450,  "base_err": 0.30, "base_rps": 890000},
    {"name": "notification-service", "base_uptime": 99.50, "base_p50": 200, "base_p99": 1800, "base_err": 2.10, "base_rps": 340000},
    {"name": "file-service",         "base_uptime": 99.97, "base_p50": 85,  "base_p99": 310,  "base_err": 0.08, "base_rps": 420000},
    {"name": "data-pipeline",        "base_uptime": 99.80, "base_p50": 250, "base_p99": 1200, "base_err": 0.45, "base_rps": 150000},
]


def _jitter(base, pct=0.15):
    return round(base * (1 + random.uniform(-pct, pct)), 2)


def _make_trend(start, end, points=7):
    trend = []
    for i in range(points):
        t = i / max(points - 1, 1)
        val = start + (end - start) * t + random.uniform(-end * 0.1, end * 0.1)
        trend.append(max(0, int(val)))
    return trend


def generate_sprint_data(seed=42):
    random.seed(seed)
    issues_selected = random.sample(ISSUE_POOL, min(16, len(ISSUE_POOL)))

    statuses = (["blocked"] * 3 + ["in_review"] * 5 + ["in_progress"] * 5 + ["done"] * 3)
    random.shuffle(statuses)
    statuses = statuses[:len(issues_selected)]

    pr_statuses_map = {
        "blocked": ["changes_requested", "open", "draft"],
        "in_review": ["approved", "changes_requested", "open"],
        "in_progress": ["draft", "open", "draft"],
        "done": ["merged"],
    }

    priorities_map = {
        "blocked": ["urgent", "high"],
        "in_review": ["high", "medium", "urgent"],
        "in_progress": ["medium", "high", "low"],
        "done": ["medium", "low", "high"],
    }

    issues = []
    now = datetime.now(timezone.utc)
    base_id = 1030

    for idx, (issue_data, status) in enumerate(zip(issues_selected, statuses)):
        dev = random.choice(DEVELOPERS)
        pr_status = random.choice(pr_statuses_map[status])
        priority = random.choice(priorities_map[status])
        issue_id = f"ENG-{base_id + idx}"
        repo = issue_data.get("repo", random.choice(REPOS))

        ci_map = {"approved": "passing", "merged": "passing",
                  "changes_requested": random.choice(["failing", "passing"]),
                  "open": random.choice(["passing", "pending"]), "draft": "pending"}

        pr = {
            "number": 830 + idx,
            "title": PR_TITLES.get(issue_data["title"], f"fix: address {issue_data['title'][:40].lower()}"),
            "status": pr_status,
            "repo": repo,
            "author": dev["name"].lower().replace(" ", "-"),
            "additions": random.randint(12, 380),
            "deletions": random.randint(3, 120),
            "review_count": random.randint(0, 4),
            "ci_status": ci_map.get(pr_status, "pending"),
        }

        slack_threads = []
        if random.random() < 0.75:
            slack_threads.append({
                "channel": random.choice(CHANNELS),
                "preview": random.choice(SLACK_PREVIEWS),
                "replies": random.randint(2, 18),
                "participants": random.randint(2, 7),
                "timestamp": random.choice(["1h ago", "2h ago", "3h ago", "5h ago", "yesterday", "2d ago"]),
            })

        docs = []
        if random.random() < 0.5:
            doc = random.choice(DOC_POOL)
            docs.append({**doc, "updated": random.choice(["1d ago", "2d ago", "3d ago", "5d ago", "1w ago"]), "status": "current"})

        blockers = []
        if status == "blocked":
            blockers = random.sample(BLOCKER_POOL, k=random.randint(1, 2))

        created = now - timedelta(days=random.randint(1, 8), hours=random.randint(0, 12))

        issues.append({
            "id": issue_id,
            "title": issue_data["title"],
            "status": status,
            "priority": priority,
            "assignee": dev,
            "source": "linear",
            "labels": issue_data["labels"],
            "created": created.isoformat(),
            "pr": pr,
            "slack_threads": slack_threads,
            "docs": docs,
            "blockers": blockers,
        })

    counts = {"blocked": 0, "in_review": 0, "in_progress": 0, "done": 0}
    for iss in issues:
        counts[iss["status"]] += 1

    total = len(issues)
    progress = int((counts["done"] / max(total, 1)) * 100)

    return {
        "sprint": {
            "name": "Sprint 24",
            "start": "2026-05-26",
            "end": "2026-06-06",
            "progress": progress,
            "goal": "Ship v2.3 auth improvements and payment reliability fixes",
        },
        "summary": {
            "total": total,
            "blocked": counts["blocked"],
            "in_review": counts["in_review"],
            "in_progress": counts["in_progress"],
            "done": counts["done"],
            "velocity_trend": [12, 15, 14, 18, 16],
        },
        "issues": issues,
    }


def generate_escalation_data(seed=42):
    random.seed(seed + 100)

    customers_selected = random.sample(CUSTOMERS, min(7, len(CUSTOMERS)))
    escalations_selected = ESCALATION_POOL[:7]

    now = datetime.now(timezone.utc)
    escalations = []
    sla_hours = {"critical": 4, "high": 8, "medium": 24, "low": 72}
    status_map = {"critical": "investigating", "high": "investigating", "medium": "waiting_on_eng", "low": "new"}

    for idx, (esc_data, customer) in enumerate(zip(escalations_selected, customers_selected)):
        esc_id = f"ESC-{2891 + idx}"
        hours_ago = random.uniform(1, 18)
        opened = now - timedelta(hours=hours_ago)
        sla_h = sla_hours[esc_data["severity"]]
        sla_deadline = opened + timedelta(hours=sla_h)
        sla_remaining = sla_deadline - now

        if sla_remaining.total_seconds() > 0:
            h, rem = divmod(int(sla_remaining.total_seconds()), 3600)
            m = rem // 60
            sla_remaining_str = f"{h}h {m}m"
        else:
            sla_remaining_str = "BREACHED"

        status = status_map.get(esc_data["severity"], "new")
        if random.random() < 0.12:
            status = "resolved"

        error_data = None
        if esc_data["error_type"]:
            count_end = random.randint(80, 500)
            error_data = {
                "error_type": esc_data["error_type"],
                "message": esc_data["error_msg"],
                "count_24h": count_end,
                "count_trend": _make_trend(random.randint(5, 30), count_end, 7),
                "first_seen": (now - timedelta(hours=random.randint(6, 36))).isoformat(),
                "sentry_issue_id": f"SENTRY-{8800 + idx}",
                "affected_users": random.randint(15, 200),
                "stack_snippet": esc_data["stack"],
            }

        related_services = []
        for svc_name in esc_data["services"]:
            svc_base = next((s for s in SERVICES if s["name"] == svc_name), None)
            if svc_base:
                st = "healthy"
                if svc_base["base_err"] > 5:
                    st = "degraded"
                elif svc_base["base_err"] > 1:
                    st = "warning"
                related_services.append({
                    "name": svc_name, "status": st,
                    "uptime_24h": round(_jitter(svc_base["base_uptime"], 0.005), 2),
                    "latency_p99": int(_jitter(svc_base["base_p99"], 0.2)),
                    "error_rate": round(_jitter(svc_base["base_err"], 0.2), 2),
                })

        slack_discussions = [{
            "channel": esc_data["channel"],
            "preview": random.choice(SLACK_PREVIEWS),
            "replies": random.randint(3, 20),
            "participants": random.randint(2, 8),
            "timestamp": f"{int(hours_ago)}h ago",
        }]

        timeline = []
        bh = opened.hour
        bm = opened.minute
        timeline.append({"time": f"{bh}:{bm:02d}", "event": "Ticket opened by customer", "type": "ticket"})
        if error_data:
            timeline.append({"time": f"{bh}:{(bm+7)%60:02d}", "event": f"Auto-linked to {error_data['sentry_issue_id']}", "type": "sentry"})
        timeline.append({"time": f"{bh}:{(bm+15)%60:02d}", "event": f"Escalated to {esc_data['team']} team", "type": "escalation"})
        timeline.append({"time": f"{(bh+1)%24}:{bm:02d}", "event": f"Thread opened in {esc_data['channel']}", "type": "slack"})
        if status in ("investigating", "waiting_on_eng"):
            timeline.append({"time": f"{(bh+1)%24}:{(bm+30)%60:02d}", "event": "Engineer assigned and investigating", "type": "engineering"})

        escalations.append({
            "id": esc_id, "customer": customer, "subject": esc_data["subject"],
            "severity": esc_data["severity"], "status": status,
            "opened": opened.isoformat(), "sla_deadline": sla_deadline.isoformat(),
            "sla_remaining": sla_remaining_str, "ticket_source": "intercom",
            "assignee": {"name": f"{esc_data['team']} On-Call", "team": esc_data["team"]},
            "error_data": error_data, "services": related_services,
            "slack_discussions": slack_discussions, "timeline": timeline,
        })

    service_health = []
    for svc in SERVICES:
        st = "healthy"
        if svc["base_err"] > 5:
            st = "degraded"
        elif svc["base_err"] > 1:
            st = "warning"
        service_health.append({
            "name": svc["name"], "status": st,
            "uptime": round(_jitter(svc["base_uptime"], 0.003), 2),
            "latency_p50": int(_jitter(svc["base_p50"], 0.15)),
            "latency_p99": int(_jitter(svc["base_p99"], 0.15)),
            "error_rate": round(_jitter(svc["base_err"], 0.15), 2),
            "requests_24h": int(_jitter(svc["base_rps"], 0.1)),
        })

    sev = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for e in escalations:
        if e["status"] != "resolved":
            sev[e["severity"]] += 1
    total_open = sum(sev.values())
    sla_at_risk = sum(1 for e in escalations if e["sla_remaining"] == "BREACHED" or
                      (e["status"] != "resolved" and "h" in e["sla_remaining"] and
                       int(e["sla_remaining"].split("h")[0]) < 2))

    return {
        "escalations": escalations,
        "service_health": service_health,
        "summary": {
            "total_open": total_open, "critical": sev["critical"], "high": sev["high"],
            "medium": sev["medium"], "low": sev["low"],
            "avg_response_time_min": random.randint(8, 22), "sla_at_risk": sla_at_risk,
        },
    }


def generate_all(seed=42):
    sprint = generate_sprint_data(seed)
    escalations = generate_escalation_data(seed)
    query_debugger = None
    if os.path.exists(REPORT_FILE):
        try:
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                query_debugger = json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sprint": sprint, "escalations": escalations, "query_debugger": query_debugger,
    }


def save_data(data=None, path=DATA_FILE, seed=42):
    if data is None:
        data = generate_all(seed)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[data_generator] Data saved to {path}")
    return data


if __name__ == "__main__":
    data = save_data()
    s = data["sprint"]["summary"]
    e = data["escalations"]["summary"]
    print(f"[data_generator] Sprint: {s['total']} issues ({s['blocked']} blocked, {s['done']} done)")
    print(f"[data_generator] Escalations: {e['total_open']} open ({e['critical']} critical, {e['sla_at_risk']} SLA at risk)")
