"""Hardware Workshop: read-only Windows hardware inventory via PowerShell CIM."""
import subprocess, json, platform

PLUGIN = {
    "name": "hardware_workshop",
    "description": "Retrieve a read-only hardware inventory for this Windows PC: computer/OS, CPU, memory modules, physical disks, video controllers, and USB devices. Does not change drivers, firmware, clocks, or hardware settings.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "inventory, cpu, memory, disks, graphics, or usb"},
    }, "required": ["action"]}
}

_QUERIES = {
    "inventory": "$o=@{}; $o.computer=Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model,TotalPhysicalMemory; $o.os=Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber; $o.cpu=Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors; $o.memory=Get-CimInstance Win32_PhysicalMemory | Select-Object Manufacturer,Capacity,Speed; $o.disks=Get-CimInstance Win32_DiskDrive | Select-Object Model,Size,InterfaceType; $o.graphics=Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,AdapterRAM; $o | ConvertTo-Json -Depth 4",
    "cpu": "Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed | ConvertTo-Json",
    "memory": "Get-CimInstance Win32_PhysicalMemory | Select-Object Manufacturer,PartNumber,Capacity,Speed | ConvertTo-Json",
    "disks": "Get-CimInstance Win32_DiskDrive | Select-Object Model,Size,InterfaceType,MediaType | ConvertTo-Json",
    "graphics": "Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,AdapterRAM,VideoModeDescription | ConvertTo-Json",
    "usb": "Get-CimInstance Win32_PnPEntity | Where-Object {$_.PNPDeviceID -like 'USB*'} | Select-Object Name,Status,PNPDeviceID | ConvertTo-Json -Depth 3",
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        if platform.system() != "Windows": return "Hardware Workshop currently supports Windows only."
        action = str((parameters or {}).get("action", "inventory")).lower()
        script = _QUERIES.get(action)
        if not script: return "Unknown action. Use inventory, cpu, memory, disks, graphics, or usb."
        proc = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script], capture_output=True, text=True, timeout=20)
        if proc.returncode: return "Hardware query failed: " + proc.stderr[-2000:]
        return (proc.stdout.strip() or "No hardware information returned.")[:12000]
    except subprocess.TimeoutExpired:
        return "Hardware inventory timed out."
    except Exception as exc:
        return f"Sir, Hardware Workshop failed: {exc}"
