
import platform
import subprocess

PLUGIN = {
    "name": "cybersecurity_analyst",
    "description": (
        "Defensive Windows security analyst. "
        "Checks firewall, Defender and startup entries."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": (
                    "quick_audit, firewall_status, "
                    "defender_status, startup_items"
                )
            },
            "limit": {
                "type": "INTEGER",
                "description": "Maximum startup entries to display."
            }
        },
        "required": ["action"]
    }
}


def powershell(command):
    if platform.system() != "Windows":
        return "This plugin currently supports Windows only."

    try:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            timeout=20,
            creationflags=getattr(
                subprocess, "CREATE_NO_WINDOW", 0
            )
        )

        if result.returncode != 0:
            return result.stderr.strip() or "Command failed."

        return result.stdout.strip() or "No information returned."

    except Exception as error:
        return f"Error: {error}"


def run(parameters, player=None, session_memory=None):
    action = str(
        parameters.get("action", "quick_audit")
    ).lower()

    if action == "firewall_status":
        return powershell(
            "Get-NetFirewallProfile | "
            "Select-Object Name,Enabled,DefaultInboundAction,"
            "DefaultOutboundAction | Format-Table -AutoSize"
        )

    elif action == "defender_status":
        return powershell(
            "Get-MpComputerStatus | "
            "Select-Object AntivirusEnabled,"
            "RealTimeProtectionEnabled,"
            "BehaviorMonitorEnabled,"
            "AntivirusSignatureLastUpdated | Format-List"
        )

    elif action == "startup_items":
        try:
            limit = max(
                1,
                min(40, int(parameters.get("limit", 20)))
            )
        except (TypeError, ValueError):
            limit = 20

        return powershell(
            f"Get-CimInstance Win32_StartupCommand | "
            f"Select-Object -First {limit} "
            "Name,Command,Location,User | Format-List"
        )

    elif action == "quick_audit":
        firewall = powershell(
            "Get-NetFirewallProfile | "
            "Select-Object Name,Enabled | Format-Table -AutoSize"
        )

        defender = powershell(
            "Get-MpComputerStatus | "
            "Select-Object AntivirusEnabled,"
            "RealTimeProtectionEnabled | Format-List"
        )

        return (
            "JARVIS SECURITY AUDIT\n\n"
            "WINDOWS FIREWALL:\n"
            + firewall
            + "\n\nMICROSOFT DEFENDER:\n"
            + defender
            + "\n\nThis audit is read-only."
        )

    return (
        "Unknown action. Available actions: "
        "quick_audit, firewall_status, "
        "defender_status, startup_items."
    )
