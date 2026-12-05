import io
import json
import platform
import re
import string
import subprocess
import sys
import time
import random
import psutil
from pathlib import Path

from core import appidentity, outcome
from core.lazyimport import LazyModule, installed

_PYAUTOGUI = installed("pyautogui")
_PYPERCLIP = installed("pyperclip")
_PYGETWINDOW = installed("pygetwindow")

if platform.system() == "Windows":
    _WIN_HIDE: dict = {"creationflags": subprocess.CREATE_NO_WINDOW}
else:
    _WIN_HIDE: dict = {}

def _configure_pyautogui(module) -> None:
    module.FAILSAFE = True
    module.PAUSE    = 0.05

pyautogui = LazyModule("pyautogui", _configure_pyautogui)
pyperclip = LazyModule("pyperclip")

def _base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent

_BASE         = _base_dir()
_CONFIG_PATH  = _BASE / "config" / "api_keys.json"
_MEMORY_PATH  = _BASE / "memory" / "long_term.json"

def _load_config() -> dict:
    try:
        return json.loads(_CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}

def _platform_os() -> str:
    return {"Windows": "windows", "Darwin": "mac", "Linux": "linux"}.get(
        platform.system(), "linux"
    )

def _get_os() -> str:
    return _load_config().get("os_system", _platform_os()).lower()

def _get_api_key() -> str:
    return _load_config().get("gemini_api_key", "")

_SAFE_SCREENSHOT_ROOTS = (Path.home(),)

def _safe_screenshot_path(requested: str | None) -> Path:
    fallback = Path.home() / "Desktop" / "jarvis_screenshot.png"
    if not requested:
        return fallback
    try:
        p = Path(requested).expanduser().resolve()
        for root in _SAFE_SCREENSHOT_ROOTS:
            if p.is_relative_to(root.resolve()):
                p.parent.mkdir(parents=True, exist_ok=True)
                return p
    except Exception:
        pass
    return fallback

def _require_pyautogui():
    if not _PYAUTOGUI:
        raise RuntimeError("PyAutoGUI not installed. Run: pip install pyautogui")

def _require_pyperclip() -> bool:
    return _PYPERCLIP

_FIRST_NAMES = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Drew", "Quinn", "Avery", "Blake", "Cameron", "Dakota", "Emerson", "Finley", "Harper"]
_LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Wilson", "Moore", "Taylor", "Anderson", "Thomas", "Jackson"]
_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "proton.me", "mail.com"]

def _random_data(data_type: str) -> str:
    dt = data_type.lower().strip()
    if dt == "first_name": return random.choice(_FIRST_NAMES)
    if dt == "last_name": return random.choice(_LAST_NAMES)
    if dt == "name": return f"{random.choice(_FIRST_NAMES)} {random.choice(_LAST_NAMES)}"
    if dt == "email":
        first, last = random.choice(_FIRST_NAMES).lower(), random.choice(_LAST_NAMES).lower()
        return f"{first}.{last}{random.randint(10, 999)}@{random.choice(_DOMAINS)}"
    if dt == "username": return f"{random.choice(_FIRST_NAMES).lower()}{random.randint(100, 9999)}"
    if dt == "password":
        chars = string.ascii_letters + string.digits + "!@#$%"
        raw = random.choice(string.ascii_uppercase) + random.choice(string.digits) + random.choice("!@#$%") + "".join(random.choices(chars, k=9))
        return "".join(random.sample(raw, len(raw)))
    if dt == "phone": return f"+1{random.randint(200,999)}{random.randint(1_000_000, 9_999_999)}"
    if dt == "birthday": return f"{random.randint(1,12):02d}/{random.randint(1,28):02d}/{random.randint(1980, 2000)}"
    if dt == "address": return f"{random.randint(100, 9999)} {random.choice(['Main St', 'Oak Ave', 'Park Blvd', 'Elm St', 'Cedar Ln'])}"
    if dt == "zip_code": return str(random.randint(10000, 99999))
    if dt == "city": return random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"])
    return f"random_{data_type}_{random.randint(1000, 9999)}"

def _user_profile() -> dict:
    try:
        if _MEMORY_PATH.exists():
            data = json.loads(_MEMORY_PATH.read_text(encoding="utf-8"))
            return {k: v.get("value", "") for k, v in data.get("identity", {}).items()}
    except Exception: pass
    return {}

def _type(text: str, interval: float = 0.03) -> str:
    _require_pyautogui()
    time.sleep(0.3)
    pyautogui.typewrite(text, interval=interval)
    return f"Typed: {text[:60]}{'…' if len(text) > 60 else ''}"

def _smart_type(text: str, clear_first: bool = True) -> str:
    _require_pyautogui()
    if clear_first:
        _clear_field()
        time.sleep(0.1)
    if len(text) > 20 and _require_pyperclip():
        pyperclip.copy(text)
        time.sleep(0.1)
        paste_key = "command" if _get_os() == "mac" else "ctrl"
        pyautogui.hotkey(paste_key, "v")
        return f"Smart-typed (clipboard): {text[:60]}{'…' if len(text) > 60 else ''}"
    pyautogui.typewrite(text, interval=0.04)
    return f"Smart-typed: {text[:60]}{'…' if len(text) > 60 else ''}"

def _click(x=None, y=None, button: str = "left", clicks: int = 1) -> str:
    _require_pyautogui()
    if x is not None and y is not None:
        pyautogui.click(x, y, button=button, clicks=clicks)
        return f"{'Double-c' if clicks == 2 else 'C'}licked ({x}, {y}) [{button}]"
    pyautogui.click(button=button, clicks=clicks)
    return f"Clicked at current position [{button}]"

def _hotkey(*keys) -> str:
    _require_pyautogui()
    pyautogui.hotkey(*keys)
    return f"Hotkey: {'+'.join(keys)}"

def _press(key: str) -> str:
    _require_pyautogui()
    pyautogui.press(key)
    return f"Pressed: {key}"

def _scroll(direction: str = "down", amount: int = 3) -> str:
    _require_pyautogui()
    vertical = direction in ("up", "down")
    amount = max(1, min(60, abs(int(amount))))
    units = amount * 120 if sys.platform == "win32" else amount
    clicks = units if direction in ("up", "right") else -units
    pyautogui.scroll(clicks) if vertical else pyautogui.hscroll(clicks)
    return f"Scrolled {direction} ×{amount}"

def _move(x: int, y: int, duration: float = 0.3) -> str:
    _require_pyautogui()
    pyautogui.moveTo(x, y, duration=duration)
    return f"Mouse → ({x}, {y})"

def _drag(x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> str:
    _require_pyautogui()
    pyautogui.moveTo(x1, y1, duration=0.2)
    pyautogui.dragTo(x2, y2, duration=duration, button="left")
    return f"Dragged ({x1},{y1}) → ({x2},{y2})"

def _clipboard_get() -> str:
    if _require_pyperclip(): return pyperclip.paste()
    _hotkey("ctrl", "c")
    time.sleep(0.2)
    return "(copied — pyperclip unavailable for read)"

def _clipboard_paste(text: str) -> str:
    if _require_pyperclip():
        pyperclip.copy(text)
        time.sleep(0.1)
        _require_pyautogui()
        paste_key = "command" if _get_os() == "mac" else "ctrl"
        pyautogui.hotkey(paste_key, "v")
        return f"Pasted: {text[:60]}{'…' if len(text) > 60 else ''}"
    return "pyperclip not available"

def _screenshot(save_path: str | None = None) -> str:
    _require_pyautogui()
    path = _safe_screenshot_path(save_path)
    img = pyautogui.screenshot()
    img.save(str(path))
    return f"Screenshot saved: {path}"

def _clear_field() -> str:
    _require_pyautogui()
    select_key = "command" if _get_os() == "mac" else "ctrl"
    pyautogui.hotkey(select_key, "a")
    time.sleep(0.1)
    pyautogui.press("delete")
    return "Field cleared"

def _focus_window(title: str) -> str:
    title = (title or "").strip()
    if not title:
        return outcome.failed("focus_window", "no window title was specified")
    if _PYGETWINDOW:
        try:
            import pygetwindow as gw
            for win in gw.getWindowsWithTitle(title):
                if win.isMinimized: win.restore()
                win.activate()
                time.sleep(0.3)
                return outcome.done("focus_window", title=win.title, verified=True)
        except Exception: pass
    os_name = _get_os()
    if os_name == "windows":
        try:
            script = f'(New-Object -ComObject WScript.Shell).AppActivate("{title}")'
            res = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], capture_output=True, timeout=5, **_WIN_HIDE)
            time.sleep(0.3)
            if res.returncode == 0: return outcome.done("focus_window", title=title, verified=True)
        except Exception: pass
    elif os_name == "mac":
        script = f'tell application "System Events" to set frontmost of (first process whose name contains "{title}") to true'
        try:
            res = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
            time.sleep(0.3)
            if res.returncode == 0: return outcome.done("focus_window", title=title, verified=True)
        except Exception: pass
    elif os_name == "linux":
        if subprocess.run(["wmctrl", "-a", title], capture_output=True, timeout=5).returncode == 0:
            time.sleep(0.3); return outcome.done("focus_window", title=title, verified=True)
    return outcome.failed("focus_window", f"could not focus '{title}'", title=title)

def _list_windows() -> str:
    titles = []
    if _PYGETWINDOW:
        try:
            import pygetwindow as gw
            titles = [w.title for w in gw.getAllWindows() if w.title.strip()]
        except Exception: pass
    if not titles:
        try:
            titles = [p.name() for p in psutil.process_iter(['name']) if p.info.get('name')]
        except Exception: pass
    unique_titles = sorted(list(set(titles)))[:30]
    return json.dumps(unique_titles, ensure_ascii=False, indent=2) if unique_titles else "No windows found."

def _close_file_explorer_windows() -> bool:
    closed_any = False
    try:
        import comtypes.client
        shell = comtypes.client.CreateObject("Shell.Application")
        for window in shell.Windows():
            try:
                doc = window.Document
                if doc:
                    path = getattr(doc, "Folder", None)
                    if path is not None or "cabinetwclass" in type(window).__name__.lower() or "explorer" in window.FullName.lower():
                        window.Quit()
                        closed_any = True
            except Exception:
                try:
                    # Fallback on the window itself if Document isn't accessible
                    window.Quit()
                    closed_any = True
                except Exception:
                    pass
    except Exception:
        pass

    try:
        import win32gui
        import win32con
        def enum_windows_callback(hwnd, extra):
            nonlocal closed_any
            if win32gui.IsWindowVisible(hwnd):
                class_name = win32gui.GetClassName(hwnd)
                if class_name == "CabinetWClass":
                    try:
                        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                        closed_any = True
                    except Exception:
                        pass
        win32gui.EnumWindows(enum_windows_callback, None)
    except Exception:
        pass

    return closed_any

def _verify_file_explorer_closed() -> bool:
    try:
        import comtypes.client
        shell = comtypes.client.CreateObject("Shell.Application")
        for _ in shell.Windows():
            return False
    except Exception:
        pass

    try:
        import win32gui
        found_cabinet = False
        def check_window_callback(hwnd, extra):
            nonlocal found_cabinet
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "CabinetWClass":
                found_cabinet = True
        win32gui.EnumWindows(check_window_callback, None)
        if found_cabinet:
            return False
    except Exception:
        pass

    return True

def _close_app(app_name: str) -> str:
    app_name = (app_name or "").strip()
    if not app_name: return outcome.failed("close_app", "no name given")
    
    lower_name = app_name.lower()
    is_explorer = any(k in lower_name for k in ["file explorer", "explorer", "windows explorer", "explorer.exe"])
    
    if is_explorer and platform.system() == "Windows":
        _close_file_explorer_windows()
        time.sleep(0.4)
        if _verify_file_explorer_closed():
            return outcome.done("close_app", app=app_name, closed="File Explorer", verified=True)
        # If any windows linger, try once more or return unverified/done depending on persistence
        _close_file_explorer_windows()
        time.sleep(0.3)
        if _verify_file_explorer_closed():
            return outcome.done("close_app", app=app_name, closed="File Explorer", verified=True)
        return outcome.unverified("close_app", "File Explorer windows were signaled to close, but some may still be open", app=app_name)

    if not appidentity._PSUTIL: return outcome.failed("close_app", "psutil missing")
    matches = appidentity.running(app_name)
    if not matches: return outcome.failed("close_app", "no match found", app=app_name)
    closed, still_open, reason = 0, 0, ""
    by_name = {}
    for match in matches: by_name.setdefault(match.label, []).append(match)
    target_name = list(by_name.items())[0][0]
    for match in matches:
        pid = getattr(match, "pid", None)
        try:
            gone, _ = appidentity.request_close(match)
            if not gone and pid: psutil.Process(pid).kill()
        except Exception as e: reason = str(e)
        time.sleep(0.2)
        if pid and psutil.pid_exists(pid): still_open += 1
        else: closed += 1
    if closed and not still_open: return outcome.done("close_app", app=app_name, closed=target_name, verified=True)
    return outcome.failed("close_app", reason or "could not close", app=app_name)

def _screen_find(description: str) -> tuple[int, int] | None:
    api_key = _get_api_key()
    if not api_key: return None
    try:
        from google import genai; from google.genai import types as gtypes; from core import gemini
        _require_pyautogui()
        w, h = pyautogui.size()
        img = pyautogui.screenshot(); buf = io.BytesIO(); img.save(buf, format="PNG")
        image_bytes = buf.getvalue()
        prompt = f"Locate UI element '{description}' in {w}x{h} screenshot. Reply: x,y or NOT_FOUND"
        response = gemini.call([gtypes.Part.from_bytes(data=image_bytes, mime_type="image/png"), prompt], tier=gemini.FAST, timeout_ms=20_000)
        if not response: return None
        text = response.text.strip()
        match = re.search(r"(\d+)\s*,\s*(\d+)", text)
        return (int(match.group(1)), int(match.group(2))) if match else None
    except Exception: return None

def computer_control(parameters: dict, response=None, player=None, session_memory=None) -> str:
    params = parameters or {}; action = params.get("action", "").lower().strip()
    if not action: return "No action specified."
    try:
        if action == "type": return _type(params.get("text", ""))
        if action == "smart_type": return _smart_type(params.get("text", ""), clear_first=params.get("clear_first", True))
        if action in ("click", "left_click"): return _click(params.get("x"), params.get("y"), "left", 1)
        if action == "double_click": return _click(params.get("x"), params.get("y"), "left", 2)
        if action == "right_click": return _click(params.get("x"), params.get("y"), "right", 1)
        if action == "move": return _move(int(params.get("x", 0)), int(params.get("y", 0)))
        if action == "drag": return _drag(int(params.get("x1", 0)), int(params.get("y1", 0)), int(params.get("x2", 0)), int(params.get("y2", 0)))
        if action == "hotkey":
            raw = params.get("keys", ""); keys = [k.strip() for k in raw.split("+")] if isinstance(raw, str) else raw
            return _hotkey(*keys)
        if action == "press": return _press(params.get("key", "enter"))
        if action == "scroll": return _scroll(direction=params.get("direction", "down"), amount=int(params.get("amount", 3)))
        if action == "copy": return _clipboard_get()
        if action == "paste": return _clipboard_paste(params.get("text", ""))
        if action == "screenshot": return _screenshot(params.get("path"))
        if action == "screen_find":
            coords = _screen_find(params.get("description", ""))
            return f"{coords[0]},{coords[1]}" if coords else "NOT_FOUND"
        if action == "screen_click":
            desc = params.get("description", ""); coords = _screen_find(desc)
            if coords: time.sleep(0.2); _click(x=coords[0], y=coords[1]); return f"Clicked '{desc}' at {coords}"
            return f"Element not found: '{desc}'"
        if action == "wait":
            secs = min(float(params.get("seconds", 1.0)), 30.0); time.sleep(secs); return f"Waited {secs}s"
        if action == "clear_field": return _clear_field()
        if action == "focus_window": return _focus_window(params.get("title", ""))
        if action == "list_windows": return _list_windows()
        if action in ("close_app", "close_application", "quit_app", "close_window"): return _close_app(params.get("app_name") or params.get("title") or params.get("text") or "")
        if action == "random_data": return _random_data(params.get("type", "name"))
        if action == "user_data":
            field = params.get("field", "name"); profile = _user_profile(); value = profile.get(field, "")
            return value if value else _random_data(field)
        return f"Unknown action: '{action}'"
    except Exception as e: return f"computer_control '{action}' failed: {e}"

TOOL = {
    "name": "computer_control",
    "description": "Direct computer control: type, click, hotkeys, scroll, move mouse, screenshots, find elements, list open windows (list_windows), focus windows (focus_window), and CLOSE an application or window (close_app).",
    "brief": "Controls the computer: type, click, hotkeys, scroll, screenshots, list_windows, focus_window, and close_app.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING"},
            "app_name": {"type": "STRING"},
            "text": {"type": "STRING"},
            "x": {"type": "INTEGER"},
            "y": {"type": "INTEGER"},
            "x1": {"type": "INTEGER"},
            "y1": {"type": "INTEGER"},
            "x2": {"type": "INTEGER"},
            "y2": {"type": "INTEGER"},
            "keys": {"type": "STRING"},
            "key": {"type": "STRING"},
            "direction": {"type": "STRING"},
            "amount": {"type": "INTEGER"},
            "seconds": {"type": "NUMBER"},
            "title": {"type": "STRING"},
            "description": {"type": "STRING"},
            "type": {"type": "STRING"},
            "field": {"type": "STRING"},
            "clear_first": {"type": "BOOLEAN"},
            "path": {"type": "STRING"}
        },
        "required": ["action"]
    },
    "handler": computer_control,
}
