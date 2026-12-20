import json
import os
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from lumora import storage


class LegacyMigrationTestCase(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.data = Path(self.temporary.name)

    def test_copies_data_without_replacing_existing_targets_or_sources(self):
        for name in ("devices", "state", "timers", "rooms"):
            (self.data / f"nexa_{name}.json").write_text(f"old {name}")
        (self.data / "lumora_state.json").write_text("new state")

        storage.migrate_legacy_data(self.data)
        (self.data / "lumora_devices.json").write_text("changed")
        storage.migrate_legacy_data(self.data)

        self.assertEqual((self.data / "nexa_devices.json").read_text(), "old devices")
        self.assertEqual((self.data / "lumora_devices.json").read_text(), "changed")
        self.assertEqual((self.data / "lumora_state.json").read_text(), "new state")
        self.assertEqual((self.data / "lumora_timers.json").read_text(), "old timers")
        self.assertEqual((self.data / "lumora_rooms.json").read_text(), "old rooms")

    def test_sqlite_backup_includes_committed_wal_data(self):
        source = self.data / "nexa_users.sqlite3"
        with closing(sqlite3.connect(source)) as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("CREATE TABLE accounts (name TEXT)")
            connection.execute("INSERT INTO accounts VALUES ('existing user')")
            connection.commit()
            self.assertTrue((self.data / "nexa_users.sqlite3-wal").exists())
            storage.migrate_legacy_data(self.data)
            with closing(sqlite3.connect(self.data / "lumora_users.sqlite3")) as migrated:
                self.assertEqual(migrated.execute("SELECT name FROM accounts").fetchall(),
                                 [("existing user",)])
        self.assertTrue(source.exists())

    def test_failure_leaves_no_partial_target_and_can_retry(self):
        source = self.data / "nexa_devices.json"
        source.write_text("original")
        with patch("lumora.storage.shutil.copyfile", side_effect=OSError("copy failed")):
            with self.assertRaisesRegex(OSError, "copy failed"):
                storage.migrate_legacy_data(self.data)
        self.assertFalse((self.data / "lumora_devices.json").exists())
        self.assertEqual(list(self.data.glob(".lumora-migration-*")), [])
        storage.migrate_legacy_data(self.data)
        self.assertEqual((self.data / "lumora_devices.json").read_text(), "original")

    def test_concurrent_target_is_not_overwritten(self):
        (self.data / "nexa_devices.json").write_text("legacy")

        def another_writer_wins(_temporary, target):
            Path(target).write_text("new data")
            raise FileExistsError(target)

        with patch("lumora.storage.os.link", side_effect=another_writer_wins):
            storage.migrate_legacy_data(self.data)
        self.assertEqual((self.data / "lumora_devices.json").read_text(), "new data")
        self.assertEqual((self.data / "nexa_devices.json").read_text(), "legacy")

    def test_webui_loads_migrated_devices_timers_and_accounts(self):
        (self.data / "nexa_devices.json").write_text(json.dumps([{"unit": 2, "name": "Lamp"}]))
        (self.data / "nexa_timers.json").write_text(json.dumps({
            "schedules": [{"id": "test", "units": [2], "action": "on",
                           "time": "08:00", "days": [0], "enabled": True}],
            "countdowns": [],
        }))
        from lumora import user_store
        user_store.initialize(self.data / "nexa_users.sqlite3", "existing", "original-password")

        env = os.environ.copy()
        env.update({"DATA_DIR": str(self.data), "SECRET_KEY": "test-secret",
                    "AUTH_USERNAME": "different", "AUTH_PASSWORD": "different-password",
                    "MQTT_ENABLED": "false", "GPIO_MODE": "mock"})
        script = """
from lumora import webui, user_store
assert webui.configured_devices[0]["name"] == "Lamp"
assert webui.timers["schedules"][0]["id"] == "test"
user = user_store.get_user_by_username(webui.USERS_FILE, "existing")
assert user and user_store.verify_password(user, "original-password")
"""
        original_directory = Path.cwd()
        try:
            os.chdir(self.data)
            result = subprocess.run(
                [sys.executable, "-c", script], cwd=Path(__file__).resolve().parent.parent,
                env=env, capture_output=True, text=True, timeout=30,
            )
        finally:
            os.chdir(original_directory)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
