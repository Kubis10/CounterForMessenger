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
        self.assertEqual(self.controller.loaded_activity, {"2024-01": 2})

    def test_activity_counts_only_in_range_and_deduplicated_messages(self):
        self.controller.from_date_entry = "2024-01-01"
        self.controller.to_date_entry = "2024-02-29"
        january = {"message_id": "j", "sender_name": "Alice",
                   "timestamp_ms": self.timestamp(2024, 1, 2)}
        february = {"message_id": "f", "senderName": "Bob",
                    "timestamp": self.timestamp(2024, 2, 1)}
        self.write_json("chat/one.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [january, {"sender_name": "Bob",
                                   "timestamp_ms": self.timestamp(2024, 3, 1)}],
        })
        self.write_json("chat/two.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [january],
        })
        encrypted = {"threadName": "Bob_123", "participants": ["Alice", "Bob"],
                     "messages": [february]}
        self.write_json("e2e/one.json", encrypted)
        self.write_json("e2e/two.json", encrypted)

        results = self.controller.extract_all_conversations()

        self.assertEqual(sum(row[3] for row in results), 2)
        self.assertEqual(self.controller.loaded_activity, {"2024-01": 1, "2024-02": 1})

    def test_activity_is_reset_on_reload(self):
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2)}],
        })
        self.controller.extract_all_conversations()
        self.controller.from_date_entry = "2024-02-01"
        self.controller.to_date_entry = "2024-02-29"

        self.controller.extract_all_conversations()

        self.assertEqual(self.controller.loaded_activity, {})

    def test_empty_date_range_keeps_participants_without_messages(self):
        self.write_json("chat/messages.json", {
            "title": "Bob",
            "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Bob", "timestamp_ms": self.timestamp(2024, 1, 1)}],
        })

        result = self.controller.extract_data("chat")

        self.assertEqual(result[1], {"Alice": 0, "Bob": 0})
        self.assertEqual(result[3:5], (0, 0))

    def test_duplicate_message_ids_are_counted_once_across_regular_files(self):
        message = {"message_id": "m1", "sender_name": "Alice",
                   "timestamp_ms": self.timestamp(2024, 1, 2), "content": "Hello",
                   "photos": [{}], "call_duration": 10}
        base = {"title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}]}
        self.write_json("chat/one.json", {**base, "messages": [message]})
        self.write_json("chat/two.json", {**base, "messages": [message]})

        result = self.controller.extract_data("chat")

        self.assertEqual(result[3:7], (1, 5, 10, 1))
        self.assertEqual(result[8], 1)
        self.assertEqual(result[12], {"Alice": 5})

    def test_identical_messages_without_ids_are_not_assumed_duplicates(self):
        message = {"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2),
                   "content": "Hi"}
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [message, message],
        })

        self.assertEqual(self.controller.extract_data("chat")[3:5], (2, 4))

    def test_e2e_same_thread_deduplicates_ids_and_counts_call_duration(self):
        message = {"messageId": "m1", "senderName": "Alice",
                   "timestamp": self.timestamp(2024, 1, 2), "text": "Hello",
                   "call_duration": 10}
        data = {"threadName": "Bob_123", "participants": ["Alice", "Bob"],
                "messages": [message]}
        self.write_json("e2e/one.json", data)
        self.write_json("e2e/two.json", data)

        results = self.controller.extract_e2e_data()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][3:7], (1, 5, 10, 1))

    def test_distinct_e2e_threads_with_same_name_do_not_merge(self):
        for thread_id in ("123", "456"):
            self.write_json(f"e2e/{thread_id}.json", {
                "threadName": f"Bob_{thread_id}", "participants": ["Alice", "Bob"],
                "messages": [{"senderName": "Bob", "timestamp": self.timestamp(2024, 1, 2),
                              "text": thread_id}],
            })

        results = self.controller.extract_all_conversations()

        self.assertEqual(len(results), 2)
        self.assertEqual(sorted(row[3] for row in results), [1, 1])

    def test_ambiguous_e2e_matches_are_not_merged_with_regular_chat(self):
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2)}],
        })
        for thread_id in ("123", "456"):
            self.write_json(f"e2e/{thread_id}.json", {
                "threadName": f"Bob_{thread_id}", "participants": ["Alice", "Bob"],
                "messages": [{"senderName": "Bob", "timestamp": self.timestamp(2024, 1, 2)}],
            })

        results = self.controller.extract_all_conversations()

        self.assertEqual(len(results), 3)
        self.assertEqual(sorted(row[3] for row in results), [1, 1, 1])

    def test_ambiguous_regular_matches_are_not_merged_with_e2e(self):
        for folder in ("chat1", "chat2"):
            self.write_json(f"{folder}/messages.json", {
                "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
                "messages": [{"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2)}],
            })
        self.write_json("e2e/bob.json", {
            "threadName": "Bob_123", "participants": ["Alice", "Bob"],
            "messages": [{"senderName": "Bob", "timestamp": self.timestamp(2024, 1, 2)}],
        })

        results = self.controller.extract_all_conversations()

        self.assertEqual(len(results), 3)
        self.assertEqual(sorted(row[3] for row in results), [1, 1, 1])

    def test_participant_mismatch_prevents_merge(self):
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2)}],
        })
        self.write_json("e2e/bob.json", {
            "threadName": "Bob_123", "participants": ["Charlie", "Bob"],
            "messages": [{"senderName": "Charlie", "timestamp": self.timestamp(2024, 1, 2)}],
        })

        self.assertEqual(len(self.controller.extract_all_conversations()), 2)

    def test_underscores_are_preserved_in_e2e_contact_names(self):
        self.write_json("e2e/chat.json", {
            "threadName": "Bob_Smith_123", "participants": ["Alice", "Bob_Smith"],
            "messages": [{"senderName": "Bob_Smith", "timestamp": self.timestamp(2024, 1, 2)}],
        })

        self.assertEqual(self.controller.extract_e2e_data()[0][0], "Bob_Smith")

    def test_records_with_same_id_but_different_content_are_not_discarded(self):
        messages = [
            {"message_id": "m1", "sender_name": "Alice",
             "timestamp_ms": self.timestamp(2024, 1, 2), "content": text}
            for text in ("One", "Two")
        ]
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": messages,
        })

        self.assertEqual(self.controller.extract_data("chat")[3:5], (2, 6))

    def test_e2e_group_chat_is_not_merged_with_private_chat(self):
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2)}],
        })
        self.write_json("e2e/bob.json", {
            "threadName": "Bob_123", "participants": ["Alice", "Bob", "Charlie"],
            "messages": [{"senderName": "Bob", "timestamp": self.timestamp(2024, 1, 2)}],
        })

        results = self.controller.extract_all_conversations()

        self.assertEqual(sorted(row[2] for row in results), ["Group", "Private"])

    def test_matching_participant_names_are_combined_case_insensitively(self):
        self.write_json("chat/messages.json", {
            "title": "Bob", "participants": [{"name": "Alice"}, {"name": "Bob"}],
            "messages": [{"sender_name": "Alice", "timestamp_ms": self.timestamp(2024, 1, 2)}],
        })
        self.write_json("e2e/bob.json", {
            "threadName": "bob_123", "participants": ["ALICE", "BOB"],
            "messages": [{"senderName": "ALICE", "timestamp": self.timestamp(2024, 1, 2)}],
        })

        results = self.controller.extract_all_conversations()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][1], {"Alice": 2, "Bob": 0})

    def test_e2e_files_without_thread_ids_remain_separate(self):
        data = {
            "threadName": "Bob", "participants": ["Alice", "Bob"],
            "messages": [{"senderName": "Bob", "timestamp": self.timestamp(2024, 1, 2)}],
        }
        self.write_json("e2e/first.json", data)
        self.write_json("e2e/second.json", data)

        results = self.controller.extract_e2e_data()

        self.assertEqual(len(results), 2)
        self.assertEqual([row[3] for row in results], [1, 1])

    def test_same_message_id_in_different_threads_is_not_deduplicated(self):
        for thread_id in ("123", "456"):
            self.write_json(f"e2e/{thread_id}.json", {
                "threadName": f"Bob_{thread_id}", "participants": ["Alice", "Bob"],
                "messages": [{"messageId": "m1", "senderName": "Bob",
                              "timestamp": self.timestamp(2024, 1, 2)}],
            })

        results = self.controller.extract_e2e_data()

        self.assertEqual(len(results), 2)
        self.assertEqual([row[3] for row in results], [1, 1])


if __name__ == "__main__":
    unittest.main()
