import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import record


class ArchiveTest(unittest.TestCase):
    def test_public_fields_close_and_conflicting_result(self):
        row = {"id": "co-sim-001", "name": "A|[X]", "gain": 5, "nev": 10, "rank": 1,
               "vehicles": 2, "lost": 0, "orbit": 1, "private": "excluded"}
        current = {"n": 2, "start_tick": 40, "started_at": 100, "ends_at": 200}
        endpoints = {
            "/v1/event": {"world": record.WORLD, "default_match_ticks": None, "season": 2},
            "/live/feed/frame": {"clock": {"season": current, "open": True}, "tick": 42, "ladder": [row]},
            "/v1/schema": {"actions": [{"kind": "build"}], "actions_count": 1, "unsupported_action_kinds": []},
            "/v1/seasons": {"world": record.WORLD, "closed": [{"season": 1, "tick": 40, "standings": [row]}]},
        }
        with tempfile.TemporaryDirectory() as tmp, patch.object(record, "ROOT", Path(tmp)), patch.object(
            record, "fetch", side_effect=endpoints.__getitem__
        ):
            record.main()
            record.main()
            record.draw(Path(tmp))
            final = Path(tmp, "seasons/0001/final.json")
            saved = json.loads(final.read_text())
            self.assertEqual(saved["status"], "final")
            self.assertEqual(set(saved["standings"][0]), {"id", "rank", "gain", "nev"})
            self.assertNotIn("A|[X]", Path(tmp, "seasons/0002/README.md").read_text())
            row["gain"] = 100
            with self.assertRaises(ValueError):
                record.main()
            self.assertEqual(saved, json.loads(final.read_text()))
