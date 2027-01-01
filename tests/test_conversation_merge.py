import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from Main import MasterWindow


def conversation(title, chat_type, count):
    return (
        title, {"Alice": count, "Bob": 0}, chat_type, count, 0, 0, 0, 0,
        0, 0, 0, 0, {},
    )


class ConversationMergeTests(unittest.TestCase):
    def test_selected_conversation_uses_loaded_snapshot(self):
        first = conversation("Alice", "private", 3)
        controller = SimpleNamespace(
            loaded_conversations=[first],
            extract_all_conversations=Mock(side_effect=AssertionError("unexpected rescan")),
        )

        self.assertIs(MasterWindow.extract_conversation(controller, "all#0"), first)
        controller.extract_all_conversations.assert_not_called()

    def test_group_with_matching_title_does_not_consume_e2e_conversation(self):
        group = conversation("Alice", "group", 2)
        private = conversation("Alice", "private", 3)
        e2e = conversation("Alice", "private", 5)
        controller = SimpleNamespace(
            directory="unused",
            lang_mdl=SimpleNamespace(TITLE_PRIVATE_CHAT="private"),
            extract_e2e_data=Mock(return_value=[e2e]),
            extract_data=Mock(side_effect=[group, private]),
            _normalize_name=MasterWindow._normalize_name,
            _merge_conversation_tuples=MasterWindow._merge_conversation_tuples,
        )

        with patch("Main.listdir", return_value=["e2e", "group", "private"]):
            results = MasterWindow.extract_all_conversations(controller)

        self.assertEqual([(row[2], row[3]) for row in results], [
            ("group", 2), ("private", 8),
        ])

    def test_group_with_matching_title_keeps_unmatched_e2e_row(self):
        group = conversation("Alice", "group", 2)
        e2e = conversation("Alice", "private", 5)
        controller = SimpleNamespace(
            directory="unused",
            lang_mdl=SimpleNamespace(TITLE_PRIVATE_CHAT="private"),
            extract_e2e_data=Mock(return_value=[e2e]),
            extract_data=Mock(return_value=group),
            _normalize_name=MasterWindow._normalize_name,
            _merge_conversation_tuples=MasterWindow._merge_conversation_tuples,
        )

        with patch("Main.listdir", return_value=["e2e", "group"]):
            results = MasterWindow.extract_all_conversations(controller)

        self.assertEqual([(row[2], row[3]) for row in results], [
            ("group", 2), ("private", 5),
        ])


if __name__ == "__main__":
    unittest.main()
