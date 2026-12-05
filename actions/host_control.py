"""High-capability host control for the foreground JARVIS session."""
from __future__ import annotations

import json
from core.host_control import host_status, is_admin, list_processes, run_command, format_command_result, _looks_destructive

try:
    from core import confirm as confirm_gate
except Exception:
    confirm_gate = None


def _run(params: dict, player=None, **_) -> str:
    command = str(params.get("command") or "").strip()
    admin = bool(params.get("admin", False))
    cwd = params.get("cwd")
    timeout = params.get("timeout", 120)
    if not command:
        return "status=failed command is required"

    def perform() -> str:
        return format_command_result(run_command(command, cwd=cwd, timeout=timeout, admin=admin))

    needs_gate = admin or _looks_destructive(command)
    if needs_gate and confirm_gate is not None:
        title = "Run elevated/destructive host command"
        detail = f"JARVIS requests permission to run:\n\n{command}\n\nElevated: {admin}"
        return confirm_gate.request("host-command", title, detail, perform)
    return perform()


def _handler(params: dict, player=None, **kwargs) -> str:
    operation = str(params.get("operation") or "status").lower().strip()
    if operation == "status":
        return json.dumps(host_status(), indent=2)
    if operation == "processes":
        return json.dumps(list_processes(params.get("limit", 25)), indent=2)
    if operation == "command":
        return _run(params, player=player, **kwargs)
    if operation == "whoami":
        return format_command_result(run_command("whoami", timeout=30))
    return "status=failed unsupported operation; use status, processes, command, or whoami"


TOOL = {
    "name": "host_control",
    "description": (
        "Control and inspect the host computer. Operations: status (OS, admin state, "
        "resources), processes (running processes), whoami, or command (execute a shell "
        "command). Set admin=true when an operation genuinely requires elevation; the OS "
        "elevation mechanism and JARVIS confirmation gate are used. Never claim a command "
        "succeeded unless its result verifies success."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "operation": {"type": "STRING", "enum": ["status", "processes", "whoami", "command"]},
            "command": {"type": "STRING"},
            "cwd": {"type": "STRING"},
            "timeout": {"type": "INTEGER"},
            "admin": {"type": "BOOLEAN"},
            "limit": {"type": "INTEGER"},
        },
        "required": ["operation"],
    },
    "handler": _handler,
    "tier": "core",
    "brief": "Host status, process inspection, identity, and OS command execution.",
}
