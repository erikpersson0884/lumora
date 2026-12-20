import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class DataIsolationTestCase(unittest.TestCase):
    def test_webui_import_with_preloaded_unconfigured_config(self):
        root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env.pop("SECRET_KEY", None)
            env.update({"DATA_DIR": directory, "GPIO_MODE": "mock", "MQTT_ENABLED": "false"})
            script = """
import sys
from unittest.mock import patch
sys.path.insert(0, "tests")
with patch("dotenv.load_dotenv"):
    from lumora import config
    assert config.SECRET_KEY is None
    import test_webui
    assert config.SECRET_KEY is None
"""
            result = subprocess.run(
                [sys.executable, "-c", script], cwd=root, env=env,
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_webui_import_and_mutations_preserve_configured_data(self):
        root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            files = {
                "nexa_devices.json": json.dumps([{"unit": 0, "name": "Existing"}]),
                "nexa_state.json": '{"0": true}',
                "nexa_rooms.json": json.dumps([{
                    "id": "room", "name": "Existing", "units": [0],
                    "x": 0, "y": 0, "w": 30, "h": 30,
                }]),
                "nexa_timers.json": json.dumps({
                    "schedules": [{"id": "existing", "unit": 0, "action": "on",
                                   "time": "08:00", "days": [0], "enabled": True}],
                    "countdowns": [],
                }),
                "nexa_users.sqlite3": "existing account data",
            }
            files.update({
                name.replace("nexa_", "lumora_", 1): contents
                for name, contents in list(files.items())
            })
            for name, contents in files.items():
                (data / name).write_text(contents)
            env = os.environ.copy()
            env.update({
                "DATA_DIR": directory,
                "SECRET_KEY": "test-secret",
                "AUTH_USERNAME": "admin",
                "AUTH_PASSWORD": "test-password",
            })
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "-s", "tests",
                 "-p", "test_webui.py",
                 "-k", "test_rooms_are_validated_saved_and_switched",
                 "-k", "test_device_can_be_renamed_and_reassigned"],
                cwd=root, env=env, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Ran 2 tests", result.stderr)
            for name, contents in files.items():
                with self.subTest(file=name):
                    self.assertEqual((data / name).read_text(), contents)
