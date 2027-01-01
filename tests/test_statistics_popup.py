import unittest
from unittest.mock import MagicMock, patch

import langs.English as english
from popups.statistics_popup import StatisticsPopup


class StatisticsPopupTests(unittest.TestCase):
    def test_missing_first_message_date_is_displayed_as_not_applicable(self):
        controller = MagicMock()
        controller.lang_mdl = english
        controller.extract_conversation.return_value = (
            "Bob", {"Alice": 0, "Bob": 0}, "Private", 0, 0, 0, 0, 0,
            0, 0, 0, 0, {},
        )
        popup = object.__new__(StatisticsPopup)

        with patch("popups.statistics_popup.tk.Toplevel.__init__", return_value=None), \
             patch.object(StatisticsPopup, "winfo_screenheight", return_value=800), \
             patch.object(StatisticsPopup, "title"), \
             patch.object(StatisticsPopup, "focus_set"), \
             patch.object(StatisticsPopup, "grab_set"), \
             patch.object(StatisticsPopup, "bind"), \
             patch("popups.statistics_popup.set_resolution"), \
             patch("popups.statistics_popup.set_icon"), \
             patch("popups.statistics_popup.apply_theme"), \
             patch("popups.statistics_popup.tk.Canvas"), \
             patch("popups.statistics_popup.tk.Listbox"), \
             patch("popups.statistics_popup.ttk.Scrollbar"), \
             patch("popups.statistics_popup.ttk.Frame"), \
             patch("popups.statistics_popup.ttk.Label") as label:
            StatisticsPopup.__init__(popup, controller, "all#0")

        rendered = [call.kwargs.get("text") for call in label.call_args_list]
        self.assertIn(f"{english.TITLE_START_DATE}: {english.TITLE_NOT_APPLICABLE}", rendered)


if __name__ == "__main__":
    unittest.main()
