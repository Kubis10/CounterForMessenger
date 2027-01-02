import unittest
from unittest.mock import MagicMock, patch
import sys
from langs import English

# Define dummy classes for tkinter
class DummyFrame:
    def __init__(self, parent=None, **kwargs):
        pass
    def pack(self, *args, **kwargs):
        pass
    def grid(self, *args, **kwargs):
        pass
    def tkraise(self, *args, **kwargs):
        pass
    def config(self, *args, **kwargs):
        pass
    def configure(self, *args, **kwargs):
        pass

class DummyScrollbar:
    def __init__(self, parent=None, **kwargs):
        pass
    def pack(self, *args, **kwargs):
        pass
    def set(self, *args, **kwargs):
        pass
    def config(self, *args, **kwargs):
        pass

class DummyTreeview:
    def __init__(self, *args, **kwargs):
        pass
    def column(self, *args, **kwargs):
        pass
    def heading(self, *args, **kwargs):
        pass
    def bind(self, *args, **kwargs):
        pass
    def pack(self, *args, **kwargs):
        pass
    def selection_set(self, *args, **kwargs):
        pass
    def selection_remove(self, *args, **kwargs):
        pass
    def selection(self, *args, **kwargs):
        return []
    def get_children(self, *args, **kwargs):
        return []
    def item(self, *args, **kwargs):
        return {'values': []}
    def delete(self, *args, **kwargs):
        pass
    def set(self, *args, **kwargs):
        pass
    def move(self, *args, **kwargs):
        pass
    def yview(self, *args, **kwargs):
        pass
    def xview(self, *args, **kwargs):
        pass
    def tag_configure(self, *args, **kwargs):
        pass
    def __setitem__(self, key, value):
        pass
    def __getitem__(self, key):
        return []

class DummyLabel:
    def __init__(self, *args, **kwargs):
        pass
    def pack(self, *args, **kwargs):
        pass
    def configure(self, *args, **kwargs):
        pass
    def bind(self, *args, **kwargs):
        pass

class DummyButton:
    def __init__(self, *args, **kwargs):
        pass
    def pack(self, *args, **kwargs):
        pass
    def configure(self, *args, **kwargs):
        pass

class DummyEntry:
    def __init__(self, *args, **kwargs):
        pass
    def pack(self, *args, **kwargs):
        pass
    def insert(self, *args, **kwargs):
        pass
    def bind(self, *args, **kwargs):
        pass
    def get(self):
        return ""
    def delete(self, *args, **kwargs):
        pass

class FilterTree:
    def __init__(self):
        self.visible = ['a', 'b', 'c']
        self.types = {'a': English.TITLE_PRIVATE_CHAT, 'b': English.TITLE_GROUP_CHAT,
                      'c': English.TITLE_PRIVATE_CHAT}
        self.names = {'a': 'Zoe', 'b': 'Mia', 'c': 'Amy'}

    def get_children(self, *args):
        return tuple(self.visible)

    def reattach(self, row, parent, index):
        if row in self.visible:
            self.visible.remove(row)
        self.visible.append(row)

    def detach(self, row):
        self.visible.remove(row)

    def set(self, row, column):
        return self.names[row] if column == 'name' else self.types[row]

    def move(self, row, parent, index):
        self.visible.remove(row)
        self.visible.insert(index, row)

    def heading(self, *args, **kwargs):
        pass

class TestMainPageSearch(unittest.TestCase):
    def setUp(self):
        # Setup mocks
        self.mock_tk = MagicMock()
        self.mock_tk.Frame = DummyFrame
        self.mock_tk.Scrollbar = DummyScrollbar
        self.mock_tk.NO = 'no'
        self.mock_tk.Scrollbar.set = MagicMock()

        self.mock_ttk = MagicMock()
        self.mock_ttk.Frame = DummyFrame
        self.mock_ttk.Treeview = DummyTreeview
        self.mock_ttk.Label = DummyLabel
        self.mock_ttk.Button = DummyButton
        self.mock_ttk.Entry = DummyEntry
        self.mock_ttk.Style = MagicMock
        self.mock_ttk.Scrollbar = DummyScrollbar

        # IMPORTANT: Link them
        self.mock_tk.ttk = self.mock_ttk

        # Create the patcher
        self.modules_patcher = patch.dict(sys.modules, {
            'tkinter': self.mock_tk,
            'tkinter.ttk': self.mock_ttk,
            'popups.statistics_popup': MagicMock(),
            'popups.multi_sort_popup': MagicMock(),
            'popups.loading_popup': MagicMock(),
            'utils': MagicMock()
        })
        self.modules_patcher.start()

        # Import module under test inside setUp to ensure it uses the mocks
        # Remove from sys.modules if it's there to force reload
        if 'gui.main_page' in sys.modules:
            del sys.modules['gui.main_page']

        import gui.main_page
        self.main_page_module = gui.main_page

        self.controller = MagicMock()
        self.controller.lang_mdl = English
        self.controller.theme_manager = MagicMock()

        # Instantiate MainPage
        self.page = self.main_page_module.MainPage(MagicMock(), self.controller)

        # Mock the treeview attribute on the instance
        self.page.treeview = MagicMock()
        self.page.search_entry = MagicMock()

    def tearDown(self):
        self.modules_patcher.stop()

    def test_search_found(self):
        print("Running test_search_found")
        self.page.treeview.get_children.return_value = ['item1', 'item2', 'item3']

        def get_item(item_id):
            if item_id == 'item1':
                return {'values': ['Alice', 'Group', 10]}
            elif item_id == 'item2':
                return {'values': ['Bob', 'Private', 5]}
            elif item_id == 'item3':
                return {'values': ['Charlie', 'Group', 20]}
            return {}

        self.page.treeview.item.side_effect = get_item
        self.page.search_entry.get.return_value = 'Alice'

        self.page.search()

        self.page.treeview.selection_set.assert_called_with(['item1'])

    def test_search_partial(self):
        print("Running test_search_partial")
        self.page.treeview.get_children.return_value = ['item1', 'item2']

        def get_item(item_id):
            if item_id == 'item1':
                return {'values': ['Superman', 'Group', 10]}
            elif item_id == 'item2':
                return {'values': ['Batman', 'Private', 5]}
            return {}
        self.page.treeview.item.side_effect = get_item
        self.page.search_entry.get.return_value = 'man'

        self.page.search()

        self.page.treeview.selection_set.assert_called_with(['item1', 'item2'])

    def test_search_numeric(self):
        print("Running test_search_numeric")
        self.page.treeview.get_children.return_value = ['item1', 'item2']

        def get_item(item_id):
            if item_id == 'item1':
                return {'values': ['Alice', 'Group', 12345]}
            elif item_id == 'item2':
                return {'values': ['Bob', 'Private', 67890]}
            return {}
        self.page.treeview.item.side_effect = get_item
        self.page.search_entry.get.return_value = '123'

        self.page.search()

        self.page.treeview.selection_set.assert_called_with(['item1'])

    def test_search_not_found(self):
        print("Running test_search_not_found")
        self.page.treeview.get_children.return_value = ['item1']
        self.page.treeview.item.return_value = {'values': ['Alice', 'Group', 10]}
        self.page.search_entry.get.return_value = 'Bob'

        self.page.search()

        self.page.treeview.selection_set.assert_called_with([])

    def test_search_ignores_case(self):
        self.page.treeview.get_children.return_value = ['item1']
        self.page.treeview.item.return_value = {'values': ['Alice', 'Group', 10]}
        self.page.search_entry.get.return_value = 'alice'

        self.page.search()

        self.page.treeview.selection_set.assert_called_with(['item1'])

    def test_empty_search_clears_selection(self):
        self.page.treeview.get_children.return_value = ['item1']
        self.page.search_entry.get.return_value = ''

        self.page.search()

        self.page.treeview.selection_set.assert_called_with([])

    def test_page_does_not_override_active_theme(self):
        self.controller.change_theme.assert_not_called()

    def test_missing_directory_keeps_existing_rows_and_shows_error(self):
        self.controller.get_directory.return_value = 'missing-directory'
        self.controller.total_messages = 42
        with patch.object(self.main_page_module.messagebox, 'showerror') as show_error:
            self.page.upload_data()
        self.page.treeview.delete.assert_not_called()
        self.assertEqual(self.controller.total_messages, 42)
        show_error.assert_called_once()

    def test_failed_reload_clears_hidden_rows_and_stale_dashboard(self):
        self.controller.get_directory.return_value = 'valid'
        self.controller.total_messages = 42
        self.page.treeview.get_children.return_value = ['visible']
        self.page._all_rows = ['visible', 'hidden']
        self.page._update_dashboard = MagicMock()
        with patch.object(self.main_page_module, 'listdir', return_value=['chat']), \
             patch.object(self.main_page_module, 'LoadingPopup', side_effect=OSError('read failed')), \
             patch.object(self.main_page_module.messagebox, 'showerror') as show_error:
            self.page.upload_data()

        self.assertEqual(set(self.page.treeview.delete.call_args.args), {'visible', 'hidden'})
        self.assertEqual(self.controller.total_messages, 0)
        self.assertEqual(self.controller.loaded_conversations, [])
        self.assertEqual(self.controller.loaded_activity, {})
        self.page._update_dashboard.assert_called_once()
        show_error.assert_called_once()

    def test_multi_sort_handles_participant_names(self):
        self.page.treeview.get_children.return_value = ['one', 'two']
        self.page.treeview.set.side_effect = lambda row, col: {
            'one': {'name': 'First', 'pep': 'Zoey, Alice'},
            'two': {'name': 'Second', 'pep': 'Bob'},
        }[row].get(col, '0')
        self.page.sort_columns = ['pep']
        self.page.columns_reversed = {'pep': False}

        self.page.apply_multi_sort()

        self.assertEqual(self.page.treeview.move.call_args_list[0].args, ('two', '', 0))

    def test_filter_restores_hidden_rows_and_preserves_visible_sort_order(self):
        tree = FilterTree()
        self.page.treeview = tree
        self.page._all_rows = tree.visible[:]
        self.page.set_treeview_theme = MagicMock()
        self.page.type_filter.get.return_value = English.TITLE_PRIVATE_CHAT

        self.page.filter_conversations()
        self.assertEqual(tree.visible, ['a', 'c'])
        tree.visible[:] = ['c', 'a']
        self.page.type_filter.get.return_value = English.TITLE_ALL_CHATS
        self.page.filter_conversations()

        self.assertEqual(tree.visible, ['c', 'b', 'a'])

    def test_dashboard_uses_loaded_totals_and_media(self):
        self.controller.loaded_conversations = [
            ('Chat', {}, 'Private', 7, 0, 0, 0, 0, 1, 2, 3, 4, {}),
        ]
        self.controller.total_conversations = 1
        self.controller.total_messages = 7
        self.controller.loaded_activity = {'2024-01': 7}
        self.page.summary_values = [MagicMock(), MagicMock(), MagicMock()]
        self.page._draw_activity = MagicMock()
        self.page._chart_offset = 2

        self.page._update_dashboard()

        for label, value in zip(self.page.summary_values, ('1', '7', '10')):
            label.configure.assert_called_once_with(text=value)
        self.assertEqual(self.page._chart_activity, {'2024-01': 7})
        self.assertEqual(self.page._chart_offset, 0)
        self.page._draw_activity.assert_called_once()

    def test_sort_with_active_filter_also_orders_hidden_conversations(self):
        tree = FilterTree()
        self.page.treeview = tree
        self.page._all_rows = tree.visible[:]
        self.page.set_treeview_theme = MagicMock()
        self.page.type_filter.get.return_value = English.TITLE_PRIVATE_CHAT
        self.page.filter_conversations()

        self.page.sort_treeview('name', False, 'stringwise')
        self.assertEqual(tree.visible, ['c', 'a'])
        self.page.type_filter.get.return_value = English.TITLE_ALL_CHATS
        self.page.filter_conversations()

        self.assertEqual(tree.visible, ['c', 'b', 'a'])

    def test_activity_chart_navigates_calendar_months_including_empty_months(self):
        self.page.chart = MagicMock()
        self.page.chart.winfo_width.return_value = 1000
        self.page.chart_previous = MagicMock()
        self.page.chart_next = MagicMock()
        self.page._chart_activity = {'2024-01': 3, '2025-03': 7}
        self.page._chart_offset = 0

        self.page._draw_activity()
        labels = [call.kwargs['text'] for call in self.page.chart.create_text.call_args_list]
        self.assertIn('2024-04', labels)
        self.assertIn('2025-03', labels)
        self.assertIn('7', labels)
        self.page.chart.create_text.reset_mock()

        self.page._move_chart(1)

        labels = [call.kwargs['text'] for call in self.page.chart.create_text.call_args_list]
        self.assertIn('2024-01', labels)
        self.assertIn('3', labels)
        self.assertNotIn('2023-12', labels)
        self.assertNotIn('2025-03', labels)
        self.page.chart_next.state.assert_called_with(['!disabled'])

if __name__ == '__main__':
    unittest.main()
