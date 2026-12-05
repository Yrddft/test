"""Host-level control primitives for JARVIS.

This module intentionally uses the operating system's own elevation mechanisms;
it never attempts to bypass UAC, sudo, polkit, or other OS security controls.
Interactive elevation is requested only when the caller explicitly asks for it.
"""
from __future__ import annotations

import json
import os
import platform
import shlex
import shutil
import subprocess
import time
from pathlib import Path


_DESTRUCTIVE = {
    "shutdown", "reboot", "restart", "format", "diskpart", "del", "erase",
    "rmdir", "rm", "mkfs", "dd", "poweroff", "halt", "kill", "taskkill",
}


def is_admin() -> bool:
    try:
        if os.name == "nt":
            import ctypes
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        return os.geteuid() == 0
    except Exception:
        return False


def host_status() -> dict:
    try:
        import psutil
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage(str(Path.home()))
        return {
            "os": platform.platform(),
            "hostname": platform.node(),
            "python": platform.python_version(),
            "architecture": platform.machine(),
            "admin": is_admin(),
            "cpu_count": os.cpu_count(),
            "memory_total_gb": round(memory.total / 1024**3, 2),
            "memory_used_percent": memory.percent,
            "home_disk_free_gb": round(disk.free / 1024**3, 2),
            "shell": os.environ.get("SHELL") or os.environ.get("ComSpec") or "unknown",
        }
    except Exception as exc:
        return {"os": platform.platform(), "admin": is_admin(), "error": str(exc)}


def list_processes(limit: int = 25) -> list[dict]:
    import psutil
    rows = []
    for p in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_percent"]):
        try:
            rows.append({k: p.info.get(k) for k in p.info})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    rows.sort(key=lambda r: float(r.get("cpu_percent") or 0), reverse=True)
    return rows[: max(1, min(int(limit), 100))]


def _looks_destructive(command: str) -> bool:
    text = command.lower().replace("\\", "/")
    tokens = set()
    try:
        tokens = {t.lstrip("/-").lower() for t in shlex.split(text, posix=os.name != "nt")}
    except Exception:
        tokens = set(text.split())
    return bool(tokens & _DESTRUCTIVE) or any(x in text for x in ("format c:", "rm -rf /", "del /s /q c:", ":(){ :|:& };:"))


def run_command(command: str, *, cwd: str | None = None, timeout: int = 120,
                admin: bool = False) -> dict:
    """Run a command as the current user, or request OS elevation when admin=True.

    Admin mode is intentionally interactive.  Capturing the elevated process's
    output is not guaranteed on Windows because UAC launches a separate process;
    callers receive an explicit status rather than a fabricated result.
    """
    command = str(command or "").strip()
    if not command:
        return {"ok": False, "error": "command is empty"}
    timeout = max(1, min(int(timeout or 120), 900))
    workdir = str(Path(cwd).expanduser()) if cwd else None

    if admin and not is_admin():
        if os.name == "nt":
            import ctypes
            # The command is passed to PowerShell through an encoded UTF-16LE
            # payload so shell quoting cannot accidentally alter the request.
            ps = f"Set-Location -LiteralPath {json.dumps(workdir or os.getcwd())}; {command}"
            encoded = __import__("base64").b64encode(ps.encode("utf-16le")).decode("ascii")
            rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell.exe",
                                                      f"-NoProfile -EncodedCommand {encoded}",
                                                      None, 1)
            if rc <= 32:
                return {"ok": False, "error": f"Windows elevation was not started (code {rc})."}
            return {"ok": True, "elevated": True,
                    "message": "Elevated command started through Windows UAC. Output is not attached to this process."}
        if shutil.which("sudo"):
            args = ["sudo", "-H", "sh", "-lc", command]
            proc = subprocess.run(args, cwd=workdir, capture_output=True, text=True, timeout=timeout)
            return {"ok": proc.returncode == 0, "elevated": True, "returncode": proc.returncode,
                    "stdout": proc.stdout[-12000:], "stderr": proc.stderr[-12000:]}
        return {"ok": False, "error": "No supported elevation mechanism (sudo) is available."}

    if admin and is_admin():
        # Already elevated; execute directly.
        pass

    shell = True
    if os.name == "nt":
        executable = os.environ.get("COMSPEC")
        kwargs = {"shell": shell, "executable": executable} if executable else {"shell": shell}
    else:
        kwargs = {"shell": shell, "executable": "/bin/sh"}

    started = time.monotonic()
    try:
        proc = subprocess.run(command, cwd=workdir, capture_output=True, text=True,
                              timeout=timeout, **kwargs)
        return {"ok": proc.returncode == 0, "elevated": bool(admin),
                "returncode": proc.returncode, "duration_seconds": round(time.monotonic() - started, 3),
                "stdout": proc.stdout[-12000:], "stderr": proc.stderr[-12000:]}
    except subprocess.TimeoutExpired as exc:
        return {"ok": False, "timeout": True, "elevated": bool(admin),
                "stdout": (exc.stdout or "")[-12000:], "stderr": (exc.stderr or "")[-12000:]}
    except Exception as exc:
        return {"ok": False, "elevated": bool(admin), "error": f"{type(exc).__name__}: {exc}"}


def format_command_result(result: dict) -> str:
    if result.get("ok"):
        parts = ["status=done", f"elevated={bool(result.get('elevated'))}"]
        if result.get("message"):
            parts.append(str(result["message"]))
        if result.get("stdout"):
            parts.append("stdout:\n" + str(result["stdout"]).strip())
        if result.get("stderr"):
            parts.append("stderr:\n" + str(result["stderr"]).strip())
        return "\n".join(parts)
    parts = ["status=failed"]
    if result.get("timeout"):
        parts.append("command timed out")
    if result.get("error"):
        parts.append(str(result["error"]))
    if result.get("stderr"):
        parts.append("stderr:\n" + str(result["stderr"]).strip())
    return "\n".join(parts)
