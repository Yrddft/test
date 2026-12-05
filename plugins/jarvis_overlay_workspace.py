
# ============================================================
# JARVIS OVERLAY + APPLICATION WORKSPACE
# Version 2.1
#
# Features:
# - Floating Iron Man-inspired HUD
# - Always-on-top overlay
# - Dragging, resizing and opacity
# - Attach/follow another application window
# - Mini, dashboard, voice and monitor modes
# - Launch Windows applications
# - Embed compatible application windows in tabs
# - Switch, detach and close application tabs
#
# Interface:
# run(parameters, player=None, session_memory=None)
#
# Requires PySide6 in the SAME Python installation as JARVIS.
# Windows is required for native external-window embedding.
# ============================================================

import os
import sys
import time
import threading
import subprocess
import ctypes
from ctypes import wintypes

# ============================================================
# PLUGIN METADATA
# IMPORTANT: parameters MUST have type OBJECT and properties.
# ============================================================

PLUGIN = {
    "name": "jarvis_overlay_workspace",
    "description": (
        "Floating holographic HUD and application workspace. "
        "Launch, embed, switch, detach and manage Windows applications."
    ),
    "version": "2.1",
    "commands": [
        "show overlay",
        "hide overlay",
        "toggle overlay",
        "overlay status",
        "attach overlay",
        "detach overlay",
        "overlay mini mode",
        "overlay dashboard mode",
        "open application",
        "launch application",
        "list workspace apps",
        "switch application",
        "detach application",
        "close application",
        "close workspace"
    ],
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "show, hide, toggle, status, attach, detach, mode, opacity, size, position, notify, open_app, switch_app, detach_app, close_app, close_workspace"
            },
            "app": {
                "type": "STRING",
                "description": "Application name or executable path."
            },
            "mode": {
                "type": "STRING",
                "description": "mini, dashboard, voice or monitor."
            },
            "text": {
                "type": "STRING",
                "description": "HUD notification text."
            },
            "opacity": {
                "type": "NUMBER",
                "description": "Opacity percentage from 20 to 100."
            },
            "width": {
                "type": "INTEGER",
                "description": "Workspace width."
            },
            "height": {
                "type": "INTEGER",
                "description": "Workspace height."
            },
            "position": {
                "type": "STRING",
                "description": "top-left, top-right, bottom-left, bottom-right or center."
            },
            "target": {
                "type": "STRING",
                "description": "Window title to attach the HUD to."
            },
            "index": {
                "type": "INTEGER",
                "description": "Application tab number, starting at 1."
            }
        },
        "required": ["action"]
    }
}


# ============================================================
# PY SIDE 6
# ============================================================

try:
    from PySide6.QtCore import (
        Qt, QTimer, QObject, Signal, Slot, QThread
    )
    from PySide6.QtGui import QWindow
    from PySide6.QtWidgets import (
        QApplication,
        QWidget,
        QFrame,
        QLabel,
        QPushButton,
        QLineEdit,
        QVBoxLayout,
        QHBoxLayout,
        QTabWidget,
        QPlainTextEdit
    )

    PYSIDE_AVAILABLE = True
    PYSIDE_ERROR = ""

except Exception as error:
    PYSIDE_AVAILABLE = False
    PYSIDE_ERROR = str(error)


# ============================================================
# GLOBAL STATE
# ============================================================

_UI = None
_BRIDGE = None
_UI_LOCK = threading.RLock()


def is_windows():
    return os.name == "nt"


def safe_int(value, default, minimum, maximum):
    try:
        return max(minimum, min(maximum, int(value)))
    except Exception:
        return default


# ============================================================
# APPLICATION COMMANDS
# ============================================================

def app_command(name):
    name = str(name).strip().strip('"')

    aliases = {
        "notepad": ["notepad.exe"],
        "calculator": ["calc.exe"],
        "calc": ["calc.exe"],
        "paint": ["mspaint.exe"],
        "explorer": ["explorer.exe"],
        "file explorer": ["explorer.exe"],
        "cmd": ["cmd.exe"],
        "command prompt": ["cmd.exe"],
        "powershell": ["powershell.exe"],
        "task manager": ["taskmgr.exe"],
        "chrome": ["chrome.exe"],
        "google chrome": ["chrome.exe"],
        "edge": ["msedge.exe"],
        "microsoft edge": ["msedge.exe"],
        "firefox": ["firefox.exe"],
        "vscode": ["code.exe"],
        "vs code": ["code.exe"],
        "word": ["winword.exe"],
        "excel": ["excel.exe"]
    }

    if name.lower() in aliases:
        return aliases[name.lower()]

    if os.path.isfile(name):
        return [name]

    return [name]


# ============================================================
# WINDOWS WINDOW UTILITIES
# ============================================================

def find_window_for_pid(pid, timeout=15):
    if not is_windows():
        return None

    user32 = ctypes.windll.user32
    matches = []

    def callback(hwnd, extra):
        process_id = wintypes.DWORD()

        user32.GetWindowThreadProcessId(
            hwnd,
            ctypes.byref(process_id)
        )

        if (
            process_id.value == pid
            and user32.IsWindowVisible(hwnd)
        ):
            length = user32.GetWindowTextLengthW(hwnd)
            buffer = ctypes.create_unicode_buffer(
                max(length + 1, 2)
            )

            user32.GetWindowTextW(
                hwnd,
                buffer,
                len(buffer)
            )

            matches.append((int(hwnd), buffer.value))

        return True

    enum_callback = wintypes.WNDENUMPROC(callback)
    deadline = time.time() + timeout

    while time.time() < deadline:
        matches.clear()
        user32.EnumWindows(enum_callback, 0)

        if matches:
            matches.sort(
                key=lambda item: bool(item[1]),
                reverse=True
            )
            return matches[0]

        time.sleep(0.3)

    return None


def find_window_by_title(search):
    if not is_windows():
        return None

    search = str(search).strip()

    if not search:
        return None

    user32 = ctypes.windll.user32
    matches = []

    def callback(hwnd, extra):
        if not user32.IsWindowVisible(hwnd):
            return True

        length = user32.GetWindowTextLengthW(hwnd)
        buffer = ctypes.create_unicode_buffer(
            max(length + 1, 2)
        )

        user32.GetWindowTextW(
            hwnd,
            buffer,
            len(buffer)
        )

        if search.lower() in buffer.value.lower():
            matches.append(int(hwnd))
            return False

        return True

    enum_callback = wintypes.WNDENUMPROC(callback)
    user32.EnumWindows(enum_callback, 0)

    return matches[0] if matches else None


# ============================================================
# QT BRIDGE
# ============================================================

if PYSIDE_AVAILABLE:

    class Bridge(QObject):
        execute = Signal(object)

        @Slot(object)
        def execute_callback(self, callback):
            try:
                callback()
            except Exception as error:
                print(
                    "[JARVIS Overlay] UI callback error:",
                    error
                )


    # ========================================================
    # EMBEDDED APPLICATION
    # ========================================================

    class EmbeddedApplication(QWidget):

        def __init__(self, name, process, hwnd, title):
            super().__init__()

            self.app_name = name
            self.process = process
            self.hwnd = hwnd
            self.title = title or name
            self.native_window = None

            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)

            try:
                self.native_window = QWindow.fromWinId(
                    wintypes.HWND(hwnd)
                )

                container = QWidget.createWindowContainer(
                    self.native_window,
                    self
                )

                container.setFocusPolicy(
                    Qt.FocusPolicy.StrongFocus
                )

                layout.addWidget(container)

            except Exception as error:
                message = QLabel(
                    "APPLICATION EMBEDDING UNAVAILABLE\n\n"
                    "The application may still be open on the desktop.\n\n"
                    + str(error)
                )
                message.setWordWrap(True)
                layout.addWidget(message)

        def detach(self):
            if is_windows() and self.hwnd:
                try:
                    user32 = ctypes.windll.user32
                    hwnd = wintypes.HWND(self.hwnd)

                    if user32.IsWindow(hwnd):
                        user32.SetParent(
                            hwnd,
                            wintypes.HWND(0)
                        )
                        user32.ShowWindow(hwnd, 5)

                except Exception as error:
                    print(
                        "[JARVIS Overlay] Detach error:",
                        error
                    )

            self.setParent(None)
            self.deleteLater()


    # ========================================================
    # MAIN HUD
    # ========================================================

    class JarvisOverlay(QWidget):

        def __init__(self, qt_app, bridge):
            super().__init__(None)

            self.qt_app = qt_app
            self.bridge = bridge

            self.attached_hwnd = None
            self.embedded_apps = []
            self.mode = "dashboard"
            self.drag_position = None

            self.setWindowTitle("JARVIS Workspace")

            self.setWindowFlags(
                Qt.WindowType.Tool
                | Qt.WindowType.FramelessWindowHint
                | Qt.WindowType.WindowStaysOnTopHint
            )

            self.setAttribute(
                Qt.WidgetAttribute.WA_TranslucentBackground
            )

            self.resize(760, 500)
            self.setMinimumSize(420, 260)

            root = QVBoxLayout(self)
            root.setContentsMargins(0, 0, 0, 0)

            self.panel = QFrame()
            self.panel.setObjectName("panel")
            root.addWidget(self.panel)

            layout = QVBoxLayout(self.panel)
            layout.setContentsMargins(14, 12, 14, 12)
            layout.setSpacing(9)

            # Header
            header = QHBoxLayout()

            self.logo = QLabel("J.A.R.V.I.S.")
            self.logo.setObjectName("logo")

            self.status = QLabel("SYSTEM ONLINE")
            self.status.setObjectName("status")

            minimize = QPushButton("—")
            close = QPushButton("×")

            minimize.setFixedWidth(30)
            close.setFixedWidth(30)

            minimize.clicked.connect(self.showMinimized)
            close.clicked.connect(self.hide)

            header.addWidget(self.logo)
            header.addStretch()
            header.addWidget(self.status)
            header.addWidget(minimize)
            header.addWidget(close)

            layout.addLayout(header)

            # Notification
            self.notification = QLabel(
                "JARVIS workspace initialized."
            )
            self.notification.setObjectName("notification")
            self.notification.setWordWrap(True)

            layout.addWidget(self.notification)

            # App launcher
            launcher = QHBoxLayout()

            self.app_input = QLineEdit()
            self.app_input.setPlaceholderText(
                "Enter application name or executable path..."
            )

            self.app_input.returnPressed.connect(
                self.open_from_input
            )

            open_button = QPushButton("OPEN APP")
            open_button.clicked.connect(
                self.open_from_input
            )

            mode_button = QPushButton("CHANGE MODE")
            mode_button.clicked.connect(
                self.cycle_mode
            )

            launcher.addWidget(self.app_input, 1)
            launcher.addWidget(open_button)
            launcher.addWidget(mode_button)

            layout.addLayout(launcher)

            # Workspace tabs
            self.tabs = QTabWidget()
            self.tabs.setTabsClosable(True)
            self.tabs.setMovable(True)

            self.tabs.tabCloseRequested.connect(
                self.close_tab
            )

            self.welcome = QPlainTextEdit()
            self.welcome.setReadOnly(True)

            self.welcome.setPlainText(
                "JARVIS APPLICATION WORKSPACE\n\n"
                "Launch an application using the input above.\n\n"
                "Compatible Windows applications may appear inside "
                "this workspace.\n\n"
                "Use tabs to switch between applications.\n\n"
                "Use DETACH APP to return an application to "
                "the normal desktop."
            )

            self.tabs.addTab(
                self.welcome,
                "WORKSPACE"
            )

            layout.addWidget(self.tabs, 1)

            # Footer
            footer = QHBoxLayout()

            self.footer = QLabel(
                "OVERLAY: FLOATING | APPS: 0"
            )
            self.footer.setObjectName("footer")

            detach = QPushButton("DETACH APP")
            detach.clicked.connect(
                self.detach_current
            )

            hide_button = QPushButton("HIDE")
            hide_button.clicked.connect(self.hide)

            footer.addWidget(self.footer)
            footer.addStretch()
            footer.addWidget(detach)
            footer.addWidget(hide_button)

            layout.addLayout(footer)

            self.setStyleSheet("""
                QWidget {
                    color: #d9f7ff;
                    font-family: Segoe UI;
                    font-size: 10pt;
                }

                #panel {
                    background: rgba(3, 17, 34, 245);
                    border: 1px solid #28c9ff;
                    border-radius: 13px;
                }

                #logo {
                    color: #63dcff;
                    font-size: 19pt;
                    font-weight: bold;
                }

                #status, #footer {
                    color: #65bcd8;
                    font-size: 8pt;
                }

                #notification {
                    color: #9cecff;
                    padding: 7px;
                    background: rgba(16, 75, 104, 90);
                    border-left: 3px solid #20caff;
                }

                QLineEdit, QPlainTextEdit, QTabWidget::pane {
                    background: rgba(4, 29, 50, 235);
                    border: 1px solid #176a91;
                    border-radius: 6px;
                }

                QLineEdit {
                    padding: 9px;
                }

                QPushButton {
                    background: rgba(8, 82, 116, 210);
                    border: 1px solid #21bce9;
                    border-radius: 6px;
                    padding: 7px 11px;
                }

                QPushButton:hover {
                    background: #087ca8;
                }

                QTabBar::tab {
                    background: #082d46;
                    border: 1px solid #176a91;
                    padding: 8px 12px;
                }

                QTabBar::tab:selected {
                    background: #0d698c;
                }
            """)

            # Follow attached window
            self.tracker = QTimer(self)
            self.tracker.setInterval(350)
            self.tracker.timeout.connect(
                self.track_attached_window
            )
            self.tracker.start()

        # ----------------------------------------------------
        # HUD CONTROLS
        # ----------------------------------------------------

        def notify(self, message):
            self.notification.setText(str(message))
            self.show()
            self.raise_()

        def set_mode(self, mode):
            mode = str(mode).lower()

            if mode not in (
                "mini",
                "dashboard",
                "voice",
                "monitor"
            ):
                self.notify("Unknown HUD mode: " + mode)
                return False

            self.mode = mode

            if mode == "mini":
                self.resize(480, 300)
                self.tabs.hide()
                self.app_input.hide()

            else:
                self.tabs.show()
                self.app_input.show()

                if mode == "dashboard":
                    self.resize(760, 500)
                elif mode == "voice":
                    self.resize(600, 390)
                elif mode == "monitor":
                    self.resize(680, 440)

            self.notify(mode.upper() + " MODE ACTIVE")
            return True

        def cycle_mode(self):
            modes = [
                "dashboard",
                "mini",
                "voice",
                "monitor"
            ]

            current = modes.index(self.mode)

            self.set_mode(
                modes[(current + 1) % len(modes)]
            )

        def set_opacity(self, value):
            value = safe_int(value, 90, 20, 100)
            self.setWindowOpacity(value / 100.0)
            self.notify(
                "Opacity set to " + str(value) + "%."
            )

        def set_position(self, position):
            screen = (
                self.screen()
                or self.qt_app.primaryScreen()
            )

            if not screen:
                return

            area = screen.availableGeometry()

            positions = {
                "top-left": (
                    area.left() + 20,
                    area.top() + 20
                ),
                "top-right": (
                    area.right() - self.width() - 20,
                    area.top() + 20
                ),
                "bottom-left": (
                    area.left() + 20,
                    area.bottom() - self.height() - 20
                ),
                "bottom-right": (
                    area.right() - self.width() - 20,
                    area.bottom() - self.height() - 20
                ),
                "center": (
                    area.center().x() - self.width() // 2,
                    area.center().y() - self.height() // 2
                )
            }

            key = str(position).lower()

            if key in positions:
                self.move(*positions[key])
                self.notify("HUD moved to " + key)

        # ----------------------------------------------------
        # APPLICATION WORKSPACE
        # ----------------------------------------------------

        def open_from_input(self):
            name = self.app_input.text().strip()

            if name:
                self.open_app(name)

        def open_app(self, name):
            if not is_windows():
                self.notify(
                    "External application embedding requires Windows."
                )
                return

            try:
                process = subprocess.Popen(
                    app_command(name),
                    shell=False
                )

            except Exception as error:
                self.notify(
                    "Could not launch application: " + str(error)
                )
                return

            self.notify("Launching " + name + "...")

            def wait_for_window():
                result = find_window_for_pid(process.pid)

                if result:
                    hwnd, title = result

                    self.bridge.execute.emit(
                        lambda: self.add_embedded_app(
                            name,
                            process,
                            hwnd,
                            title
                        )
                    )

                else:
                    self.bridge.execute.emit(
                        lambda: self.notify(
                            name + " launched, but its window "
                            "could not be found for embedding."
                        )
                    )

            threading.Thread(
                target=wait_for_window,
                daemon=True
            ).start()

        def add_embedded_app(
            self,
            name,
            process,
            hwnd,
            title
        ):
            try:
                page = EmbeddedApplication(
                    name,
                    process,
                    hwnd,
                    title
                )

                self.embedded_apps.append(page)

                index = self.tabs.addTab(
                    page,
                    (title or name)[:25]
                )

                self.tabs.setCurrentIndex(index)
                self.update_footer()

                self.notify(
                    name + " opened in JARVIS workspace."
                )

            except Exception as error:
                self.notify(
                    "Embedding failed: " + str(error)
                )

        def close_tab(self, index):
            widget = self.tabs.widget(index)

            if isinstance(widget, EmbeddedApplication):
                if widget in self.embedded_apps:
                    self.embedded_apps.remove(widget)

                widget.detach()

            self.tabs.removeTab(index)
            self.update_footer()

        def detach_current(self):
            widget = self.tabs.currentWidget()

            if not isinstance(
                widget,
                EmbeddedApplication
            ):
                self.notify(
                    "Select an application tab first."
                )
                return

            name = widget.app_name

            if widget in self.embedded_apps:
                self.embedded_apps.remove(widget)

            index = self.tabs.currentIndex()

            widget.detach()
            self.tabs.removeTab(index)

            self.notify(name + " detached to desktop.")
            self.update_footer()

        def close_current_app(self):
            widget = self.tabs.currentWidget()

            if not isinstance(
                widget,
                EmbeddedApplication
            ):
                self.notify(
                    "Select an application tab first."
                )
                return

            name = widget.app_name
            process = widget.process

            if widget in self.embedded_apps:
                self.embedded_apps.remove(widget)

            index = self.tabs.currentIndex()

            self.tabs.removeTab(index)
            widget.detach()

            try:
                process.terminate()
            except Exception:
                pass

            self.notify(
                name + " termination requested."
            )
            self.update_footer()

        def update_footer(self):
            state = (
                "ATTACHED"
                if self.attached_hwnd
                else "FLOATING"
            )

            self.footer.setText(
                "OVERLAY: "
                + state
                + " | APPS: "
                + str(len(self.embedded_apps))
            )

        # ----------------------------------------------------
        # ATTACH HUD TO ANOTHER WINDOW
        # ----------------------------------------------------

        def attach_to(self, title):
            hwnd = find_window_by_title(title)

            if not hwnd:
                self.notify(
                    "Could not find window: " + title
                )
                return

            self.attached_hwnd = hwnd

            self.notify("HUD attached to " + title)
            self.update_footer()

        def detach_overlay(self):
            self.attached_hwnd = None

            self.notify(
                "HUD detached. Floating mode active."
            )

            self.update_footer()

        def track_attached_window(self):
            if not self.attached_hwnd or not is_windows():
                return

            try:
                user32 = ctypes.windll.user32
                hwnd = wintypes.HWND(self.attached_hwnd)

                if not user32.IsWindow(hwnd):
                    self.attached_hwnd = None
                    self.update_footer()
                    return

                if user32.IsIconic(hwnd):
                    self.hide()
                    return

                rect = wintypes.RECT()

                if not user32.GetWindowRect(
                    hwnd,
                    ctypes.byref(rect)
                ):
                    return

                self.show()

                self.move(
                    rect.right - self.width() - 18,
                    rect.top + 55
                )

            except Exception:
                self.attached_hwnd = None
                self.update_footer()

        # ----------------------------------------------------
        # DRAGGING
        # ----------------------------------------------------

        def mousePressEvent(self, event):
            if event.button() == Qt.MouseButton.LeftButton:
                self.drag_position = (
                    event.globalPosition().toPoint()
                    - self.frameGeometry().topLeft()
                )
                event.accept()

        def mouseMoveEvent(self, event):
            if (
                self.drag_position is not None
                and event.buttons()
                & Qt.MouseButton.LeftButton
            ):
                self.move(
                    event.globalPosition().toPoint()
                    - self.drag_position
                )

                self.attached_hwnd = None
                self.update_footer()
                event.accept()

        def mouseReleaseEvent(self, event):
            self.drag_position = None

        def closeEvent(self, event):
            event.ignore()
            self.hide()


# ============================================================
# UI INITIALIZATION
# ============================================================

def get_ui():
    global _UI, _BRIDGE

    if not PYSIDE_AVAILABLE:
        return None

    with _UI_LOCK:
        if _UI is not None:
            return _UI

        qt_app = QApplication.instance()

        if qt_app is None:
            return None

        # Qt widgets must be created on the QApplication thread.
        if QThread.currentThread() != qt_app.thread():
            return None

        bridge = Bridge()

        ui = JarvisOverlay(qt_app, bridge)

        bridge.execute.connect(
            bridge.execute_callback,
            Qt.ConnectionType.QueuedConnection
        )

        qt_app.aboutToQuit.connect(ui.deleteLater)

        _BRIDGE = bridge
        _UI = ui

        return _UI


# ============================================================
# PLUGIN ENTRY POINT
# ============================================================

def run(parameters: dict, player=None, session_memory=None):

    if not isinstance(parameters, dict):
        parameters = {}

    if not PYSIDE_AVAILABLE:
        return (
            "PySide6 is unavailable in JARVIS Python:\n"
            + sys.executable
            + "\n"
            + PYSIDE_ERROR
        )

    ui = get_ui()

    if ui is None:
        qt_app = QApplication.instance()

        if qt_app is None:
            return (
                "No existing QApplication found. "
                "This plugin requires JARVIS's existing Qt desktop application."
            )

        return (
            "The plugin was called outside JARVIS's Qt GUI thread. "
            "The overlay must be initialized from the GUI thread."
        )

    action = str(
        parameters.get("action", "show")
    ).lower().replace(" ", "_")

    app_name = str(
        parameters.get("app", "")
    ).strip()

    mode = str(
        parameters.get("mode", "dashboard")
    ).lower()

    def queue(callback):
        ui.bridge.execute.emit(callback)

    # --------------------------------------------------------
    # VISIBILITY
    # --------------------------------------------------------

    if action in ("show", "show_overlay", "workspace"):
        queue(lambda: (ui.show(), ui.raise_()))
        return "JARVIS workspace opened."

    if action in ("hide", "hide_overlay"):
        queue(ui.hide)
        return "JARVIS workspace hidden."

    if action in ("toggle", "toggle_overlay"):
        queue(
            lambda: (
                ui.hide()
                if ui.isVisible()
                else (ui.show(), ui.raise_())
            )
        )
        return "JARVIS overlay toggle requested."

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if action in ("status", "overlay_status", "list_apps"):
        names = [
            item.app_name
            for item in ui.embedded_apps
        ]

        return (
            "Overlay visible: "
            + str(ui.isVisible())
            + ". Mode: "
            + ui.mode
            + ". Workspace apps: "
            + (", ".join(names) if names else "none")
        )

    # --------------------------------------------------------
    # MODE
    # --------------------------------------------------------

    if action in ("mode", "set_mode"):
        queue(lambda: ui.set_mode(mode))
        return "Changing HUD mode to " + mode + "."

    # --------------------------------------------------------
    # OPACITY
    # --------------------------------------------------------

    if action in ("opacity", "set_opacity"):
        opacity = safe_int(
            parameters.get("opacity", 90),
            90,
            20,
            100
        )

        queue(lambda: ui.set_opacity(opacity))

        return (
            "Overlay opacity change requested: "
            + str(opacity)
            + "%."
        )

    # --------------------------------------------------------
    # SIZE
    # --------------------------------------------------------

    if action in ("size", "resize"):
        width = safe_int(
            parameters.get("width", 760),
            760,
            420,
            1600
        )

        height = safe_int(
            parameters.get("height", 500),
            500,
            260,
            1100
        )

        queue(lambda: ui.resize(width, height))

        return "Workspace resize requested."

    # --------------------------------------------------------
    # POSITION
    # --------------------------------------------------------

    if action in ("position", "move"):
        position = str(
            parameters.get("position", "top-right")
        )

        queue(lambda: ui.set_position(position))

        return "Moving HUD to " + position + "."

    # --------------------------------------------------------
    # NOTIFICATIONS
    # --------------------------------------------------------

    if action in ("notify", "message", "text"):
        message = str(
            parameters.get("text", "")
        )

        if not message:
            return "Please provide notification text."

        queue(lambda: ui.notify(message))
        return "HUD notification requested."

    # --------------------------------------------------------
    # ATTACH / DETACH HUD
    # --------------------------------------------------------

    if action in ("attach", "attach_overlay"):
        target = str(
            parameters.get("target", "")
        )

        if not target:
            return "Please specify an application window."

        queue(lambda: ui.attach_to(target))
        return "Attaching HUD to " + target + "."

    if action in ("detach", "detach_overlay"):
        queue(ui.detach_overlay)
        return "HUD detach requested."

    # --------------------------------------------------------
    # LAUNCH APPLICATION
    # --------------------------------------------------------

    if action in (
        "open_app",
        "open_application",
        "launch_app",
        "launch_application"
    ):
        if not app_name:
            return "Please specify an application to open."

        queue(lambda: ui.open_app(app_name))
        return "Launching " + app_name + "."

    # --------------------------------------------------------
    # SWITCH APPLICATION TAB
    # --------------------------------------------------------

    if action in ("switch_app", "switch_application"):
        index = safe_int(
            parameters.get("index", 1),
            1,
            1,
            100
        ) - 1

        def switch_tab():
            count = ui.tabs.count()

            if count:
                selected = max(0, min(index, count - 1))
                ui.tabs.setCurrentIndex(selected)

        queue(switch_tab)
        return "Switching workspace tab."

    # --------------------------------------------------------
    # DETACH EMBEDDED APPLICATION
    # --------------------------------------------------------

    if action in ("detach_app", "detach_application"):
        queue(ui.detach_current)
        return "Detaching selected application."

    # --------------------------------------------------------
    # CLOSE EMBEDDED APPLICATION
    # --------------------------------------------------------

    if action in ("close_app", "close_application"):
        queue(ui.close_current_app)
        return "Closing selected application."

    # --------------------------------------------------------
    # CLOSE WORKSPACE
    # Applications are detached, not terminated.
    # --------------------------------------------------------

    if action in ("close_workspace", "quit_workspace"):

        def close_workspace():
            for app in list(ui.embedded_apps):
                app.detach()

            ui.embedded_apps.clear()
            ui.tabs.clear()
            ui.hide()
            ui.update_footer()

        queue(close_workspace)

        return "Workspace closed. Applications detached."

    # --------------------------------------------------------
    # UNKNOWN ACTION
    # --------------------------------------------------------

    return (
        "Unknown action. Available actions: "
        "show, hide, toggle, status, mode, opacity, size, "
        "position, notify, attach, detach, open_app, "
        "switch_app, detach_app, close_app, close_workspace."
    )
