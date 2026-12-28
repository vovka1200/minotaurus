import os
import subprocess
import sys
import unittest
from pathlib import Path

from localization import preferred_language


class LocalizationTests(unittest.TestCase):
    def test_language_selection(self):
        self.assertEqual(preferred_language({}, ["ru_RU.UTF-8"]), "ru")
        self.assertEqual(preferred_language({}, ["fr_FR"]), "en")
        self.assertEqual(preferred_language({"language": "en"}, ["ru"]), "en")
        self.assertEqual(preferred_language({"language": "ru"}, ["en"]), "ru")
        self.assertEqual(preferred_language({"language": "unknown"}, ["ru"]), "ru")
        self.assertEqual(preferred_language(None, []), "en")

    def test_english_build_worker(self):
        # Start a fresh interpreter, just like a build requested by the GUI.
        code = """
import random
import re
import minotaurus as m
from preview.maze_preview import ROOM_NAMES, MARKER_STYLES
assert ROOM_NAMES["bedroom"] == "Bedroom"
assert MARKER_STYLES["entrance"][0] == "Entrance"
assert m.ROOM_LABELS["living_room"] == "living room"
assert m._gear_options("skeleton", False)[0]["bow"] == "Bow"
assert m._monster_tooltip("trap", "possible").startswith("Possible trap")
assert "Iron boots" in m._monster_tooltip("zombie", m._monster_nbt("zombie", random.Random(1), "iron_sword", "iron"))
assert "limit" in m.operation_summary({"maze": {"east": m.COMMAND_LIMIT + 1}})[1]
rows = m._chest_rows({"maze": {"courtyard_counts": dict.fromkeys(m.MAZE_COURTYARD_TYPES, 1)}})
assert len(rows) == len(m.MAZE_COURTYARD_TYPES)
assert all(not re.search("[А-Яа-я]", name) for name, _, _ in rows)
"""
        subprocess.run(
            [sys.executable, "-c", code], check=True, cwd=Path(__file__).resolve().parents[1],
            env={**os.environ, "MINOTAURUS_GUI_LANGUAGE": "en"},
        )
