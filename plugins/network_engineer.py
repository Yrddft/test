"""Network Engineer: bounded, read-only connectivity diagnostics."""
import socket, subprocess, platform, re

PLUGIN = {
    "name": "network_engineer",
    "description": "Diagnose network connectivity using DNS lookup, a bounded ping, route trace, or local hostname/IP information. This is a diagnostic tool, not a port scanner or network attack tool.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "local_info, dns_lookup, ping, or trace_route"},
        "host": {"type": "STRING", "description": "Hostname or IP address for DNS, ping, or route trace"},
    }, "required": ["action"]}
}

def _host(value):
    h = str(value or "").strip()
    if not h or len(h) > 253 or not re.fullmatch(r"[A-Za-z0-9.-]+", h):
        raise ValueError("Provide a valid hostname or IP address.")
    return h

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        action = str(p.get("action", "local_info")).lower()
        if action == "local_info":
            host = socket.gethostname()
            ips = sorted({x[4][0] for x in socket.getaddrinfo(host, None)})
            return f"Computer: {host}\nLocal addresses: {', '.join(ips)}\nPlatform: {platform.platform()}"
        host = _host(p.get("host"))
        if action == "dns_lookup":
            rows = sorted({x[4][0] for x in socket.getaddrinfo(host, None)})
            return f"DNS results for {host}:\n" + "\n".join(rows)
        if action == "ping":
            cmd = ["ping", "-n", "4", "-w", "1500", host] if platform.system() == "Windows" else ["ping", "-c", "4", "-W", "2", host]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=12)
            return (proc.stdout + proc.stderr)[-6000:] or f"Ping exit code: {proc.returncode}"
        if action == "trace_route":
            cmd = ["tracert", "-d", "-h", "12", "-w", "700", host] if platform.system() == "Windows" else ["traceroute", "-n", "-m", "12", "-w", "1", host]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            return (proc.stdout + proc.stderr)[-7000:] or f"Trace exit code: {proc.returncode}"
        return "Unknown action. Use local_info, dns_lookup, ping, or trace_route."
    except FileNotFoundError as exc:
        return f"Required system utility is unavailable: {exc}."
    except subprocess.TimeoutExpired:
        return "Network diagnostic timed out."
    except Exception as exc:
        return f"Sir, Network Engineer failed: {exc}"
