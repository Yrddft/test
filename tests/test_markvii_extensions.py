import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from core.action_loader import discover_actions
from core.host_control import host_status, run_command
from core.intelligence import IntelligenceEngine
from actions.computer_control import computer_control, _close_file_explorer_windows, _verify_file_explorer_closed


class MarkVIIExtensionsTests(unittest.TestCase):
    def test_new_actions_discover(self):
        registry = discover_actions(Path(__file__).resolve().parents[1] / "actions", logger=lambda _: None)
        for name in ("host_control", "jarvis_intelligence", "jarvis_diagnostics", "jarvis_project"):
            self.assertTrue(registry.has(name), name)

    def test_host_status_has_core_fields(self):
        status = host_status()
        self.assertIn("os", status)
        self.assertIn("admin", status)
        self.assertIn("python", status)

    def test_command_execution(self):
        command = "echo markvii" if __import__("os").name == "nt" else "printf markvii"
        result = run_command(command, timeout=10)
        self.assertTrue(result["ok"], result)
        self.assertIn("markvii", result.get("stdout", "").lower())

    def test_intelligence_persistence(self):
        with tempfile.TemporaryDirectory() as td:
            import core.intelligence as module
            old = module.STATE_FILE
            module.STATE_FILE = Path(td) / "state.json"
            try:
                engine = IntelligenceEngine()
                goal = engine.add_goal("Test project")
                engine.record_decision("architecture", "use modular tools")
                engine.record_outcome("Test project", "created", True)
                loaded = IntelligenceEngine()
                self.assertEqual(loaded.active_goals()[0]["id"], goal.id)
                self.assertEqual(loaded.state["decisions"][0]["decision"], "use modular tools")
                self.assertTrue(loaded.state["outcomes"][0]["success"])
            finally:
                module.STATE_FILE = old

    @patch("platform.system", return_value="Windows")
    @patch("actions.computer_control._close_file_explorer_windows")
    @patch("actions.computer_control._verify_file_explorer_closed")
    def test_computer_control_close_app_file_explorer(self, mock_verify, mock_close_windows, mock_platform):
        mock_verify.return_value = True
        mock_close_windows.return_value = True

        for app_name in ["File Explorer", "explorer", "windows explorer", "explorer.exe"]:
            res = computer_control({"action": "close_app", "app_name": app_name})
            self.assertIn("status=done", res)
            self.assertIn('closed="File Explorer"', res)

    @patch("platform.system", return_value="Windows")
    @patch("comtypes.client.CreateObject")
    @patch("win32gui.EnumWindows")
    def test_file_explorer_targeted_closure_mechanism(self, mock_enum_windows, mock_create_object, mock_platform):
        mock_shell = MagicMock()
        mock_window = MagicMock()
        mock_window.Document = MagicMock()
        mock_shell.Windows.return_value = [mock_window]
        mock_create_object.return_value = mock_shell

        closed = _close_file_explorer_windows()
        self.assertTrue(closed)
        mock_window.Quit.assert_called()

    @patch("platform.system", return_value="Windows")
    @patch("comtypes.client.CreateObject")
    @patch("win32gui.EnumWindows")
    def test_verify_file_explorer_closed(self, mock_enum_windows, mock_create_object, mock_platform):
        mock_shell = MagicMock()
        mock_shell.Windows.return_value = []
        mock_create_object.return_value = mock_shell

        verified = _verify_file_explorer_closed()
        self.assertTrue(verified)


if __name__ == "__main__":
    unittest.main()
