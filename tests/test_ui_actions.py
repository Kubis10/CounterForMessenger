import unittest
import importlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from Main import MasterWindow
from gui.config_page import ConfigurationPage
from popups.loading_popup import LoadingPopup
from popups.settings_popup import SettingsPopup


class WidgetState(dict):
    def update(self):
        pass


class UIActionTests(unittest.TestCase):
    def test_dashboard_labels_exist_in_every_language(self):
        language_directory = Path(__file__).resolve().parent.parent / "langs"
        for path in language_directory.glob("*.py"):
            if path.name == "__init__.py":
                continue
            with self.subTest(language=path.stem):
                language = importlib.import_module(f"langs.{path.stem}")
                for name in ("TITLE_ALL_CHATS", "TITLE_MEDIA", "TITLE_ACTIVITY"):
                    self.assertTrue(getattr(language, name))

    def test_page_size_is_capped_to_screen(self):
        frame = Mock()
        app = SimpleNamespace(
            frames={"MainPage": [1375, 700, frame]},
            winfo_screenwidth=Mock(return_value=1024),
            winfo_screenheight=Mock(return_value=768),
        )
        with patch("Main.set_resolution") as set_resolution:
            MasterWindow.show_frame(app, "MainPage")
        set_resolution.assert_called_once_with(app, 984, 688)
        frame.tkraise.assert_called_once()

    def test_application_restores_saved_theme(self):
        app = object.__new__(MasterWindow)
        app.load_data = Mock(side_effect=lambda: setattr(app, "theme", "dark"))
        app.title = Mock()
        app.refresh_frames = Mock()
        app.show_frame = Mock()
        manager = MagicMock()
        manager.themes = {"default": object(), "dark": object()}

        with patch("Main.tk.Tk.__init__", return_value=None), \
             patch("Main.tk.Frame"), patch("Main.set_icon"), \
             patch("Main.ThemeManager", return_value=manager), \
             patch("Main.exists", return_value=False):
            MasterWindow.__init__(app)

        manager.apply.assert_called_once_with("dark")

    def test_settings_apply_theme_to_recreated_main_page(self):
        old_page = Mock()
        new_page = Mock()
        controller = Mock()
        controller.frames = {"MainPage": [0, 0, new_page]}
        popup = SimpleNamespace(
            controller=controller,
            parent=old_page,
            username_label=Mock(),
            directory_label=Mock(),
            language_label=Mock(),
            from_date_entry=Mock(),
            to_date_entry=Mock(),
            theme_var=Mock(),
            destroy=Mock(),
        )
        popup.theme_var.get.return_value = "dark"

        SettingsPopup.setup(popup)

        controller.change_theme.assert_called_once_with("dark")
        new_page.set_treeview_theme.assert_called_once()
        new_page.set_icons.assert_called_once()
        old_page.set_icons.assert_not_called()
        popup.destroy.assert_called_once()

    def test_cancelling_folder_selection_keeps_existing_selection(self):
        for page_class in (ConfigurationPage, SettingsPopup):
            with self.subTest(page=page_class.__name__):
                page = SimpleNamespace(directory_label=Mock())
                with patch("tkinter.filedialog.askdirectory", return_value=""):
                    page_class.open_file_explorer(page)
                page.directory_label.config.assert_not_called()

    def test_selecting_folder_updates_label(self):
        for page_class in (ConfigurationPage, SettingsPopup):
            with self.subTest(page=page_class.__name__):
                page = SimpleNamespace(directory_label=Mock())
                with patch("tkinter.filedialog.askdirectory", return_value="C:/export"):
                    page_class.open_file_explorer(page)
                page.directory_label.config.assert_called_once_with(text="C:/export/")

    def test_loading_keeps_snapshot_and_updates_profile_totals(self):
        row = ("Bob", {"Alice": 1}, "Private", 3, 10, 0, 1, 0, 0, 0, 0, 0, {})
        controller = SimpleNamespace(
            get_directory=Mock(return_value="valid"),
            extract_all_conversations=Mock(return_value=[row]),
        )
        popup = SimpleNamespace(
            controller=controller,
            module=SimpleNamespace(TITLE_NO_SELECTION="None selected", TITLE_LOADING_CHAT="Loading"),
            progress_bar=WidgetState(value=0),
            progress_label=WidgetState(),
            destroy=Mock(),
        )
        tree = Mock()

        LoadingPopup.load_conversations(popup, tree, 1)

        self.assertEqual(controller.loaded_conversations, [row])
        self.assertEqual((controller.total_messages, controller.sent_messages,
                          controller.total_chars, controller.total_conversations), (3, 1, 10, 1))
        tree.insert.assert_called_once()
        self.assertEqual(tree.insert.call_args.kwargs["values"][1], "Alice")
        popup.destroy.assert_called_once()


if __name__ == "__main__":
    unittest.main()
