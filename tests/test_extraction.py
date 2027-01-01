import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from Main import MasterWindow


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.controller = object.__new__(MasterWindow)
        self.controller.directory = str(self.root) + "/"
        self.controller.username = "Alice"
        self.controller.from_date_entry = "2024-01-02"
        self.controller.to_date_entry = "2024-01-02"
        self.controller.lang_mdl = SimpleNamespace(
            TITLE_NOT_APPLICABLE="N/A",
            TITLE_GROUP_CHAT="Group",
            TITLE_PRIVATE_CHAT="Private",
        )

    @staticmethod
    def timestamp(year, month, day, hour=0):
        return int(datetime(year, month, day, hour).timestamp() * 1000)

    def write_json(self, relative_path, data):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_legacy_schema_counts_only_messages_within_inclusive_dates(self):
        self.write_json("chat/messages.json", {
            "title": "Bob",
            "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [
                {"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2),
                 "content": "Hi", "photos": [{}, {}], "call_duration": 5},
                {"sender_name": "Bob", "timestamp_ms": self.timestamp(2024, 1, 2, 23),
                 "content": "Hey", "gifs": [{}]},
                {"sender_name": "Bob", "timestamp_ms": self.timestamp(2024, 1, 3),
                 "content": "excluded"},
            ],
        })

        result = self.controller.extract_data("chat")

        self.assertEqual(result[:7], ("Bob", {"Alice": 1, "Bob": 1}, "Private", 2, 5, 5, 1))
        self.assertEqual(result[7], self.timestamp(2024, 1, 2))
        self.assertEqual(result[8:12], (2, 1, 0, 0))
        self.assertEqual(result[12], {"Alice": 2, "Bob": 3})

    def test_new_schema_media_and_legacy_mojibake(self):
        self.write_json("chat/messages.json", {
            "threadName": "Bob",
            "participants": ["Alice", "Bob"],
            "messages": [{
                "senderName": "Alice",
                "timestamp": self.timestamp(2024, 1, 2),
                "text": "Za\u00c5\u00bcel\u00c3\u00b3\u00c5\u0082\u00c4\u0087",
                "media": [{}, {}],
            }],
        })

        result = self.controller.extract_data("chat")

        self.assertEqual(result[3:5], (1, len("Za\u017cel\u00f3\u0142\u0107")))
        self.assertEqual(result[8:12], (2, 0, 0, 0))

    def test_e2e_and_regular_private_conversations_are_merged(self):
        self.write_json("chat/messages.json", {
            "title": "Bob",
            "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Bob", "timestamp_ms": self.timestamp(2024, 1, 2),
                          "content": "old"}],
        })
        self.write_json("e2e/bob.json", {
            "threadName": "Bob_123",
            "participants": ["Alice", "Bob"],
            "messages": [{"senderName": "Alice", "timestamp": self.timestamp(2024, 1, 2),
                          "text": "new"}],
        })

        results = self.controller.extract_all_conversations()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][3:5], (2, 6))
        self.assertEqual(results[0][1], {"Alice": 1, "Bob": 1})

    def test_empty_date_range_keeps_participants_without_messages(self):
        self.write_json("chat/messages.json", {
            "title": "Bob",
            "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Bob", "timestamp_ms": self.timestamp(2024, 1, 1)}],
        })

        result = self.controller.extract_data("chat")

        self.assertEqual(result[1], {"Alice": 0, "Bob": 0})
        self.assertEqual(result[3:5], (0, 0))


if __name__ == "__main__":
    unittest.main()
