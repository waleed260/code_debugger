"""Offline (no-LLM) infrastructure analysis.

Deterministic fallback for the 5 infrastructure agents. Uses psutil only and
always returns a markdown report, so the Infrastructure view keeps working
when the LLM API key is missing, invalid or the network is down.
"""

from __future__ import annotations

import json
import socket
import subprocess
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def _pct(value: float) -> str:
    return f"{value:.1f}%"


def _system_snapshot() -> Dict[str, Any]:
    import psutil

    cpu = psutil.cpu_percent(interval=0.3)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    net = psutil.net_io_counters()

    procs: List[Dict[str, Any]] = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(proc.info)
        except Exception:
            pass
    procs.sort(key=lambda p: p.get("memory_percent") or 0, reverse=True)

    try:
        uptime_s = int(datetime.now(timezone.utc).timestamp() - psutil.boot_time())
    except Exception:
        uptime_s = 0

    return {
        "cpu_percent": cpu,
        "cpu_count": psutil.cpu_count() or 1,
        "memory_percent": mem.percent,
        "memory_used_gb": round(mem.used / 1024**3, 2),
        "memory_total_gb": round(mem.total / 1024**3, 2),
        "disk_percent": disk.percent,
        "disk_used_gb": round(disk.used / 1024**3, 2),
        "disk_total_gb": round(disk.total / 1024**3, 2),
        "net_sent_mb": round(net.bytes_sent / 1024**2, 2),
        "net_recv_mb": round(net.bytes_recv / 1024**2, 2),
        "top_processes": procs[:8],
        "uptime_hours": round(uptime_s / 3600, 1),
    }


def _docker_status() -> Dict[str, Any]:
    try:
        proc = subprocess.run(
            ["docker", "ps", "-a", "--format", "{{json .}}"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode != 0:
            return {"available": False, "containers": []}
        containers = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        return {"available": True, "containers": containers}
    except Exception:
        return {"available": False, "containers": []}


def _open_ports(host: str = "127.0.0.1") -> List[int]:
    ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 3306, 5432, 6379, 8080, 8443, 27017]
    found: List[int] = []
    for port in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.15)
        try:
            if sock.connect_ex((host, port)) == 0:
                found.append(port)
        except Exception:
            pass
        finally:
            sock.close()
    return found


def _health_score(snap: Dict[str, Any]) -> int:
    score = 100
    score -= max(0.0, snap["cpu_percent"] - 70) * 0.8
    score -= max(0.0, snap["memory_percent"] - 75) * 0.8
    score -= max(0.0, snap["disk_percent"] - 80) * 1.0
    return max(0, min(100, int(round(score))))


def _tier(percent: float) -> str:
    if percent >= 90:
        return "Critical"
    if percent >= 75:
        return "Warning"
    return "Healthy"


def _proc_table(procs: List[Dict[str, Any]]) -> str:
    if not procs:
        return "_No process data available._"
    rows = ["| PID | Process | CPU % | Memory % |", "| --- | --- | --- | --- |"]
    for p in procs[:6]:
        rows.append(
            f"| {p.get('pid')} | {p.get('name') or '?'} | "
            f"{p.get('cpu_percent') or 0:.1f} | {p.get('memory_percent') or 0:.1f} |"
        )
    return "\n".join(rows)


def _agent_infrastructure() -> Dict[str, Any]:
    snap = _system_snapshot()
    docker = _docker_status()
    score = _health_score(snap)

    issues: List[str] = []
    recs: List[str] = []
    if snap["cpu_percent"] >= 75:
        issues.append(f"High CPU load ({_pct(snap['cpu_percent'])})")
        recs.append("Find the top CPU consumer and profile or scale it.")
    if snap["memory_percent"] >= 75:
        issues.append(f"High memory usage ({_pct(snap['memory_percent'])})")
        recs.append("Check for memory leaks and limit process memory.")
    if snap["disk_percent"] >= 80:
        issues.append(f"Low disk space ({_pct(snap['disk_percent'])} used)")
        recs.append("Rotate logs and remove unused files or images.")
    if not issues:
        issues.append("No resource pressure detected")
    if not recs:
        recs.append("Keep monitoring; current utilization is in a safe range.")

    docker_text = (
        f"{len(docker['containers'])} container(s) found"
        if docker["available"]
        else "Docker daemon not reachable"
    )

    body = [
        "## Infrastructure Analysis Report",
        "",
        f"**Overall health score:** {score}/100 ({'Healthy' if score >= 80 else 'Needs attention'})",
        "",
        "**Mode:** offline local analysis",
        "",
        "### Resource utilization",
        f"- **CPU:** {_pct(snap['cpu_percent'])} across {snap['cpu_count']} cores — {_tier(snap['cpu_percent'])}",
        f"- **Memory:** {_pct(snap['memory_percent'])} ({snap['memory_used_gb']} / {snap['memory_total_gb']} GB) — {_tier(snap['memory_percent'])}",
        f"- **Disk:** {_pct(snap['disk_percent'])} ({snap['disk_used_gb']} / {snap['disk_total_gb']} GB) — {_tier(snap['disk_percent'])}",
        f"- **Network:** {snap['net_sent_mb']} MB sent / {snap['net_recv_mb']} MB received",
        f"- **Uptime:** {snap['uptime_hours']} hours",
        f"- **Containers:** {docker_text}",
        "",
        "### Top processes",
        _proc_table(snap["top_processes"]),
        "",
        "### Issues",
        *[f"{i + 1}. {issue}" for i, issue in enumerate(issues)],
        "",
        "### Recommendations",
        *[f"{i + 1}. {rec}" for i, rec in enumerate(recs)],
    ]
    return {"agent": "InfrastructureAnalyzer", "output": "\n".join(body), "data": snap, "score": score}


def _agent_security() -> Dict[str, Any]:
    import psutil

    ports = _open_ports()
    risky = [p for p in ports if p in (21, 23, 3306, 5432, 6379, 27017)]
    try:
        conns = [
            c for c in psutil.net_connections(kind="inet")
            if c.status == "ESTABLISHED"
        ]
    except Exception:
        conns = []

    score = 100 - len(risky) * 12
    if len(conns) > 100:
        score -= 10
    score = max(0, min(100, score))

    rows = ["| Port | Service | Risk |", "| --- | --- | --- |"]
    names = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP",
             110: "POP3", 143: "IMAP", 443: "HTTPS", 3306: "MySQL", 5432: "PostgreSQL",
             6379: "Redis", 8080: "HTTP-alt", 8443: "HTTPS-alt", 27017: "MongoDB"}
    if ports:
        for p in ports:
            rows.append(f"| {p} | {names.get(p, 'unknown')} | {'High' if p in risky else 'Low'} |")
    else:
        rows.append("| — | No common ports open | — |")

    recs = [
        "Close any service that does not need network access.",
        "Use a firewall and bind databases/Redis to localhost only.",
        "Enforce key-based SSH and disable password login.",
        "Keep TLS certificates valid and renew before expiry.",
    ]

    body = [
        "## Security Audit Report",
        "",
        f"**Security score:** {score}/100",
        "",
        "**Mode:** offline local analysis",
        "",
        "### Open ports on localhost",
        *rows,
        "",
        f"### Active outbound/established connections: {len(conns)}",
    ]
    if risky:
        body += ["", "### Critical findings", *[f"- Port {p} ({names.get(p, 'unknown')}) is open and risky" for p in risky]]
    body += ["", "### Recommendations", *[f"{i + 1}. {r}" for i, r in enumerate(recs)]]
    return {"agent": "SecurityAuditor", "output": "\n".join(body), "data": {"open_ports": ports, "connections": len(conns)}, "score": score}


def _agent_performance() -> Dict[str, Any]:
    snap = _system_snapshot()
    score = _health_score(snap)
    bottlenecks = []
    if snap["cpu_percent"] >= 70:
        bottlenecks.append(f"CPU near saturation ({_pct(snap['cpu_percent'])})")
    if snap["memory_percent"] >= 70:
        bottlenecks.append(f"Memory pressure ({_pct(snap['memory_percent'])})")
    if snap["disk_percent"] >= 80:
        bottlenecks.append(f"Disk almost full ({_pct(snap['disk_percent'])})")
    if not bottlenecks:
        bottlenecks.append("No active bottleneck detected")

    body = [
        "## Performance Optimization Report",
        "",
        f"**Performance score:** {score}/100",
        "",
        "**Mode:** offline local analysis",
        "",
        "### Bottlenecks identified",
        *[f"{i + 1}. {b}" for i, b in enumerate(bottlenecks)],
        "",
        "### Top resource consumers",
        _proc_table(snap["top_processes"]),
        "",
        "### Quick wins",
        "1. Add caching for repeated expensive calls.",
        "2. Use async I/O or a connection pool for network and DB work.",
        "3. Stream large payloads instead of loading them fully in memory.",
        "4. Batch disk and network writes to cut syscall overhead.",
    ]
    return {"agent": "PerformanceOptimizer", "output": "\n".join(body), "data": snap, "score": score}


def _agent_cost() -> Dict[str, Any]:
    snap = _system_snapshot()
    # Rough sizing heuristic: estimate a comparable cloud VM monthly price
    # from vCPU + RAM so the report is useful without cloud billing access.
    vcpu = snap["cpu_count"]
    ram = snap["memory_total_gb"]
    est_vm = round(max(5.0, vcpu * 4.0 + ram * 1.5), 2)
    util = (snap["cpu_percent"] + snap["memory_percent"]) / 2
    idle_ratio = max(0.0, 1 - util / 100)

    body = [
        "## Cost Management Report",
        "",
        "**Mode:** offline local analysis (heuristic estimate, no billing API)",
        "",
        f"- **Machine profile:** {vcpu} vCPU / {ram} GB RAM / {snap['disk_total_gb']} GB disk",
        f"- **Average utilization:** {util:.1f}%",
        f"- **Estimated monthly VM cost:** ~${est_vm:,.2f}",
        f"- **Potential spend tied to idle capacity:** ~${est_vm * idle_ratio:,.2f} ({idle_ratio * 100:.0f}%)",
        "",
        "### Optimization opportunities",
        "1. Right-size instances to match real peak usage.",
        "2. Stop or schedule idle dev and CI machines outside working hours.",
        "3. Use object storage lifecycle rules for old logs and backups.",
        "4. Move steady workloads to reserved/committed pricing.",
        "",
        "### Note",
        "Connect a cloud provider billing API for exact cost data.",
    ]
    return {"agent": "CostManager", "output": "\n".join(body), "data": {"utilization": util, "estimated_vm_cost": est_vm}, "score": int(max(0, 100 - idle_ratio * 100))}


def _agent_incident(description: Optional[str] = None) -> Dict[str, Any]:
    snap = _system_snapshot()
    text = (description or "").lower()
    severity = "P3"
    if any(k in text for k in ("down", "outage", "data loss", "breach", "production")):
        severity = "P0"
    elif any(k in text for k in ("error", "fail", "crash", "timeout", "latency")):
        severity = "P1"
    elif text:
        severity = "P2"

    issues = []
    if snap["cpu_percent"] >= 85:
        issues.append("CPU saturation")
    if snap["memory_percent"] >= 85:
        issues.append("Memory exhaustion")
    if snap["disk_percent"] >= 90:
        issues.append("Disk full")
    if not issues:
        issues.append("No local resource anomaly right now")

    body = [
        "## Incident Response Report",
        "",
        f"**Severity:** {severity}",
        "",
        f"**Status:** Investigating",
        "",
        "**Mode:** offline local analysis",
        "",
        f"### Reported incident\n{description.strip() if description and description.strip() else 'Proactive check — no incident description provided.'}",
        "",
        "### Current system snapshot",
        f"- CPU {_pct(snap['cpu_percent'])}, Memory {_pct(snap['memory_percent'])}, Disk {_pct(snap['disk_percent'])}",
        f"- Anomalies: {', '.join(issues)}",
        "",
        "### Immediate actions",
        "1. Confirm the affected service and user impact.",
        "2. Capture logs and metrics before changing anything.",
        "3. Roll back the most recent deployment if the incident started after it.",
        "4. Scale or restart the failing component only after evidence is saved.",
        "",
        "### Prevention",
        "1. Add alerts on saturation and error-rate spikes.",
        "2. Document a rollback runbook.",
        "3. Run a postmortem with clear owners and dates.",
    ]
    return {"agent": "IncidentResponder", "output": "\n".join(body), "data": snap, "score": 100}


def analyze_infrastructure_locally(agent_type: str, incident_description: Optional[str] = None) -> Dict[str, Any]:
    """Return a deterministic offline report for one infrastructure agent."""
    handlers = {
        "infrastructure": lambda: _agent_infrastructure(),
        "security": lambda: _agent_security(),
        "performance": lambda: _agent_performance(),
        "cost": lambda: _agent_cost(),
        "incident": lambda: _agent_incident(incident_description),
    }
    if agent_type not in handlers:
        raise ValueError(f"Unknown agent type: {agent_type}")
    return handlers[agent_type]()
