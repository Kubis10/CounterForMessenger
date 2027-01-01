"""
Main page module for CounterForMessenger
"""
import tkinter as tk
from tkinter import ttk, messagebox
from os import listdir
from functools import cmp_to_key
from math import ceil

from popups.statistics_popup import StatisticsPopup
from popups.multi_sort_popup import MultiSortPopup
from popups.loading_popup import LoadingPopup
from utils import PREFIX

class MainPage(tk.Frame):
    """Main panel of the application showing message statistics"""

    def __init__(self, parent, controller):
        """
        Initialize the main page

        Args:
            parent: Parent widget
            controller: Controller object for managing application state
        """
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.module = self.controller.lang_mdl

        self.nav = ttk.Frame(self, padding=(16, 20), style='Nav.TFrame')
        self.main = ttk.Frame(self, style='Main.TFrame')
        self.nav.pack(side='left', fill='y')
        self.main.pack(side='left', fill='both', expand=True)

        ttk.Label(self.nav, text=self.module.TITLE_APP_NAME, style="NavTitle.TLabel",
                  wraplength=180).pack(side='top', anchor='w', padx=8, pady=(0, 24))

        self.home_button = ttk.Button(
            self.nav, image=self.controller.theme_manager.get_icon("home"),
            text=self.module.TITLE_HOME, compound='left', style="Nav.TButton",
            command=lambda: self.treeview.focus_set()
        )
        self.home_button.pack(side='top', fill='x', pady=(0, 4))

        self.upload_button = ttk.Button(
            self.nav, image=self.controller.theme_manager.get_icon("upload"),
            text=self.module.TITLE_UPLOAD_MESSAGES, compound='left', style="Nav.TButton",
            command=self.upload_data
        )
        self.upload_button.pack(side='top', fill='x', pady=4)

        ttk.Button(
            self.nav, text=self.module.TITLE_MULTI_SORT, style="Nav.TButton",
            command=lambda: MultiSortPopup(
                self.controller, self.columns[:], {**self.column_titles},
                self.columns_reversed, self.sort_columns, self.apply_multi_sort
            )
        ).pack(side='top', fill='x', pady=4)

        self.exit_button = ttk.Button(
            self.nav, image=self.controller.theme_manager.get_icon("exit"),
            text=self.module.TITLE_EXIT, compound='left', style="Nav.TButton",
            command=self.controller.destroy
        )
        self.exit_button.pack(side='bottom', fill='x')
        self.settings_button = ttk.Button(
            self.nav, image=self.controller.theme_manager.get_icon("settings"),
            text=self.module.TITLE_SETTINGS, compound='left', style="Nav.TButton",
            command=self._show_settings_popup
        )
        self.settings_button.pack(side='bottom', fill='x', pady=4)
        self.profile_button = ttk.Button(
            self.nav, image=self.controller.theme_manager.get_icon("profile"),
            text=self.module.TITLE_PROFILE, compound='left', style="Nav.TButton",
            command=self._show_profile_popup
        )
        self.profile_button.pack(side='bottom', fill='x', pady=4)

        self.top_bar = ttk.Frame(self.main, style="Main.TFrame")
        self.top_bar.pack(side="top", fill="x", padx=20, pady=(16, 10))
        self.title = ttk.Label(
            self.top_bar, text=self.module.TITLE_HOME, style="DashboardTitle.TLabel",
        )
        self.title.pack(side='left')

        cards = ttk.Frame(self.main, style="Main.TFrame")
        cards.pack(side='top', fill='x', padx=20, pady=(0, 12))
        self.summary_values = []
        for label in (self.module.TITLE_NUMBER_OF_CHATS, self.module.TITLE_TOTAL_MESSAGES,
                      self.module.TITLE_MEDIA):
            card = ttk.Frame(cards, padding=(14, 10), style="Card.TFrame")
            card.pack(side='left', fill='both', expand=True, padx=(0, 8))
            ttk.Label(card, text=label, style="Card.TLabel", wraplength=250).pack(anchor='w')
            value = ttk.Label(card, text="0", style="CardValue.TLabel")
            value.pack(anchor='w', pady=(4, 0))
            self.summary_values.append(value)

        chart_header = ttk.Frame(self.main, style="Main.TFrame")
        chart_header.pack(side='top', fill='x', padx=20)
        chart_title = ttk.Label(
            chart_header,
            text=(f'{self.module.TITLE_ACTIVITY}: {self.module.TITLE_NUMBER_OF_MSGS} / '
                  f'{self.module.TITLE_PER_MONTH} ({self.module.TITLE_ALL_CHATS})'),
            style="Section.TLabel"
        )
        self.chart_next = ttk.Button(chart_header, text=">", width=3, command=lambda: self._move_chart(-1))
        self.chart_next.pack(side='right', padx=(4, 0))
        self.chart_previous = ttk.Button(chart_header, text="<", width=3, command=lambda: self._move_chart(1))
        self.chart_previous.pack(side='right')
        chart_title.pack(side='left', fill='x', expand=True)
        chart_title.bind('<Configure>', lambda event: chart_title.configure(wraplength=event.width))
        self.chart = tk.Canvas(self.main, height=132, highlightthickness=0)
        self.chart.pack(side='top', fill='x', padx=20, pady=(6, 12))
        self._chart_activity = {}
        self._chart_offset = 0
        self.chart.bind('<Configure>', lambda event: self._draw_activity())

        toolbar = ttk.Frame(self.main, style="Main.TFrame")
        toolbar.pack(side='top', fill='x', padx=20, pady=(0, 8))
        self.search_entry = ttk.Entry(toolbar, width=25, style="Dashboard.TEntry")
        self.search_entry.pack(side='left', fill='x', expand=True)
        self.search_entry.insert(0, self.module.TITLE_SEARCH)
        self.search_entry.bind(
            "<FocusIn>",
            lambda e: self.search_entry.delete(0, "end") if self.search_entry.get() ==
            self.module.TITLE_SEARCH else None
        )
        self.search_entry.bind("<Return>", lambda event: self.search())
        self.search_button = ttk.Button(
            toolbar, image=self.controller.theme_manager.get_icon("search"), command=self.search
        )
        self.search_button.pack(side='left', padx=(6, 8))
        filter_options = (self.module.TITLE_ALL_CHATS, self.module.TITLE_PRIVATE_CHAT, self.module.TITLE_GROUP_CHAT)
        self.type_filter = ttk.Combobox(
            toolbar, state='readonly', width=min(max(map(len, filter_options)) + 1, 25), values=filter_options
        )
        self.type_filter.current(0)
        self.type_filter.bind('<<ComboboxSelected>>', lambda event: self.filter_conversations())
        self.type_filter.pack(side='left', padx=(0, 8))
        ttk.Button(
            toolbar, text=self.module.TITLE_STATISTICS, style="Primary.TButton",
            command=self.show_statistics
        ).pack(side='left')

        table_frame = ttk.Frame(self.main, style="Main.TFrame")
        table_frame.pack(side="top", fill="both", expand=True, padx=20, pady=(0, 16))

        # Build treeview for message data projection
        scrollbar = tk.Scrollbar(table_frame)
        horizontal_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal')
        self.treeview = ttk.Treeview(
            table_frame, height=20, yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set, style='Custom.Treeview'
        )
        columns = {
            'name': self.module.TITLE_NAME,
            'pep': self.module.TITLE_PARTICIPANTS,
            'type': self.module.TITLE_CHAT_TYPE,
            'msg': self.module.TITLE_NUMBER_OF_MSGS,
            'call': self.module.TITLE_CALL_DURATION,
            'photos': self.module.TITLE_NUMBER_OF_PHOTOS,
            'gifs': self.module.TITLE_NUMBER_OF_GIFS,
            'videos': self.module.TITLE_NUMBER_OF_VIDEOS,
            'files': self.module.TITLE_NUMBER_OF_FILES,
        }
        self.treeview.column('#0', width=0, stretch=tk.NO)
        self.treeview['columns'] = tuple(columns.keys())
        self.treeview.column('name', width=220, anchor='w')
        self.treeview.column('pep', width=90, anchor='center')
        self.treeview.column('type', width=100, anchor='center')
        self.treeview.column('msg', width=120, anchor='e')
        self.treeview.column('call', width=140, anchor='e')
        self.treeview.column('photos', width=100, anchor='e')
        self.treeview.column('gifs', width=90, anchor='e')
        self.treeview.column('videos', width=90, anchor='e')
        self.treeview.column('files', width=90, anchor='e')
        for keyword, text in columns.items():
            self.treeview.heading(keyword, text=text, anchor='center')
        self.treeview.bind('<Button-3>', lambda event: self.deselect())
        self.treeview.bind('<Double-1>', lambda event: self.show_statistics())
        self.treeview.bind('<Return>', lambda event: self.show_statistics())
        self._all_rows = []

        # Ordered list of columns (so we can display them in a fixed order)
        self.columns = [
            'name',
            'pep',
            'type',
            'msg',
            'call',
            'photos',
            'gifs',
            'videos',
            'files'
        ]
        self.column_titles = columns

        # Ordered list of columns to sort by
        self.sort_columns = []

        # Store the biases for each column in one place
        self.column_biases = {
            "name": "stringwise",
            "pep": "stringwise",
            "type": "stringwise",
            "msg": "numberwise",
            "call": "numberwise",
            "photos": "numberwise",
            "gifs": "numberwise",
            "videos": "numberwise",
            "files": "numberwise",
        }

        # Store whether each column is reversed (for multi-sort)
        self.columns_reversed = dict()

        horizontal_scrollbar.pack(side='bottom', fill='x')
        horizontal_scrollbar.config(command=self.treeview.xview)
        scrollbar.pack(side='right', fill='y')
        self.treeview.pack(side='left', fill='both', expand=1)
        scrollbar.config(command=self.treeview.yview)

    def _update_dashboard(self):
        conversations = self.controller.loaded_conversations
        media = sum(sum(conversation[8:12]) for conversation in conversations)
        for label, value in zip(
            self.summary_values,
            (self.controller.total_conversations, self.controller.total_messages, media),
        ):
            label.configure(text=f'{value:,}')
        self._chart_activity = dict(self.controller.loaded_activity)
        self._chart_offset = 0
        self._draw_activity()

    def _move_chart(self, direction):
        if not self._chart_activity:
            return
        months = sorted(self._chart_activity)
        first_year, first_month = map(int, months[0].split('-'))
        last_year, last_month = map(int, months[-1].split('-'))
        first = first_year * 12 + first_month - 1
        last = last_year * 12 + last_month - 1
        max_offset = (last - first) // 12
        self._chart_offset = max(0, min(max_offset, self._chart_offset + direction))
        self._draw_activity()

    def _draw_activity(self):
        theme = self.controller.get_theme()
        self.chart.configure(background=theme.CHART_BG)
        self.chart.delete('all')
        width = max(self.chart.winfo_width(), 240)
        if not self._chart_activity:
            self.chart.create_text(
                width / 2, 66, text=self.module.TITLE_NOT_APPLICABLE,
                fill=theme.CHART_TEXT, font=('Segoe UI', 10)
            )
            self.chart_previous.state(['disabled'])
            self.chart_next.state(['disabled'])
            return

        months = sorted(self._chart_activity)
        first_year, first_month = map(int, months[0].split('-'))
        last_year, last_month = map(int, months[-1].split('-'))
        first = first_year * 12 + first_month - 1
        end = last_year * 12 + last_month - 1 - self._chart_offset * 12
        start = max(first, end - 11)
        self.chart_previous.state(['!disabled'] if start > first else ['disabled'])
        self.chart_next.state(['!disabled'] if self._chart_offset else ['disabled'])
        values = []
        for month_index in range(start, end + 1):
            year, month = divmod(month_index, 12)
            key = f'{year:04d}-{month + 1:02d}'
            values.append((key, self._chart_activity.get(key, 0)))

        max_count = max(count for _, count in values) or 1
        left, right, baseline = 10, width - 10, 104
        self.chart.create_line(left, baseline, right, baseline, fill=theme.CHART_GRID)
        slot = (right - left) / len(values)
        label_step = max(1, ceil(62 / slot))
        for index, (month, count) in enumerate(values):
            x = left + slot * (index + 0.5)
            bar_width = min(slot * 0.55, 32)
            if count:
                height = max(2, 72 * count / max_count)
                self.chart.create_rectangle(
                    x - bar_width / 2, baseline - height, x + bar_width / 2, baseline,
                    fill=theme.CHART_ACCENT, outline=''
                )
            is_last = index == len(values) - 1
            if is_last or (index % label_step == 0 and (len(values) - 1 - index) * slot >= 55):
                self.chart.create_text(x, 118, text=month, fill=theme.CHART_TEXT, font=('Segoe UI', 8))
                if count:
                    self.chart.create_text(
                        x, baseline - 72 * count / max_count - 8,
                        text=str(count), fill=theme.CHART_TEXT, font=('Segoe UI', 8)
                    )

    def filter_conversations(self):
        visible_rows = self.treeview.get_children()
        visible = iter(visible_rows)
        visible_set = set(visible_rows)
        self._all_rows = [next(visible) if row in visible_set else row for row in self._all_rows]
        selected_type = self.type_filter.get()
        show_all = selected_type == self.module.TITLE_ALL_CHATS
        for row in self._all_rows:
            self.treeview.reattach(row, '', 'end')
            if not show_all and self.treeview.set(row, 'type') != selected_type:
                self.treeview.detach(row)
        self.set_treeview_theme()

    def _prepare_sort(self):
        for row in self._all_rows:
            self.treeview.reattach(row, '', 'end')

    def _finish_sort(self):
        self._all_rows = list(self.treeview.get_children())
        if self.type_filter.get() in (self.module.TITLE_PRIVATE_CHAT, self.module.TITLE_GROUP_CHAT):
            self.filter_conversations()
        else:
            self.set_treeview_theme()

    def _show_settings_popup(self):
        """Show the settings popup"""
        from popups.settings_popup import SettingsPopup
        SettingsPopup(self.controller, self)

    def _show_profile_popup(self):
        """Show the profile popup"""
        from popups.profile_popup import ProfilePopup
        ProfilePopup(self.controller)

    def deselect(self):
        """
        Remove current treeview selection
        Invoked on <Button-3> (right-click)
        """
        self.treeview.selection_remove(self.treeview.selection())

    def search(self):
        """
        Search for text in the treeview and highlight matching rows
        Highlight all messages whose values contain the query at least once
        """
        query = self.search_entry.get().casefold()
        selections = []
        if query:
            for child in self.treeview.get_children():
                for value in self.treeview.item(child)['values']:
                    if query in str(value).casefold():
                        selections.append(child)
                        break
        self.treeview.selection_set(selections)
        if selections:
            self.treeview.see(selections[0])

    def upload_data(self):
        """
        Load data into the treeview
        Invoked by pressing the upload button
        """
        try:
            directory = self.controller.get_directory()
            conversations = len(listdir(directory))
        except OSError as error:
            messagebox.showerror(self.module.TITLE_NO_SELECTION, str(error), parent=self)
            return

        rows = set(self._all_rows).union(self.treeview.get_children())
        self.treeview.delete(*rows)
        self._all_rows = []
        try:
            LoadingPopup(self.controller, conversations, self.treeview)
            self._all_rows = list(self.treeview.get_children())
            self.type_filter.current(0)
            self._update_dashboard()

            # Bind general purpose handler to column clicks
            self.treeview.heading('msg', command=lambda col='msg': self.click_column(col, False, 'numberwise'))
            self.treeview.heading('name', command=lambda col='name': self.click_column(col, False, 'stringwise'))
            self.treeview.heading('type', command=lambda col='type': self.click_column(col, False, 'stringwise'))
            self.treeview.heading('call', command=lambda col='call': self.click_column(col, False, 'numberwise'))
            self.treeview.heading('photos', command=lambda col='photos': self.click_column(col, False, 'numberwise'))
            self.treeview.heading('gifs', command=lambda col='gifs': self.click_column(col, False, 'numberwise'))
            self.treeview.heading('videos', command=lambda col='videos': self.click_column(col, False, 'numberwise'))
            self.treeview.heading('files', command=lambda col='files': self.click_column(col, False, 'numberwise'))

            self.set_treeview_theme()

        except OSError as error:
            self.controller.loaded_conversations = []
            self.controller.loaded_activity = {}
            self.controller.sent_messages = 0
            self.controller.total_messages = 0
            self.controller.total_chars = 0
            self.controller.total_conversations = 0
            self._update_dashboard()
            messagebox.showerror(self.module.TITLE_NO_SELECTION, str(error), parent=self)

    def set_icons(self):
        """
        Setting up the icons of the page based on the theme via theme manager
        """
        manager = self.controller.theme_manager
        self.home_button.configure(image=manager.get_icon("home"))
        self.search_button.configure(image=manager.get_icon("search"))
        self.upload_button.configure(image=manager.get_icon("upload"))
        self.exit_button.configure(image=manager.get_icon("exit"))
        self.settings_button.configure(image=manager.get_icon("settings"))
        self.profile_button.configure(image=manager.get_icon("profile"))
        self._draw_activity()

    def set_treeview_theme(self):
        """
        Sets up the background of each item for a specific theme

        NOTE: this happens here because the theme class doesn't know how
        we want to display the children of the treeview
        """
        theme = self.controller.get_theme()
        for i, item in enumerate(self.treeview.get_children()):
            tag = "even" if i % 2 == 0 else "odd"
            self.treeview.item(item, tags=(tag,))
        self.treeview.tag_configure("even", background=theme.TREEVIEW_EVEN_ROW)
        self.treeview.tag_configure("odd", background=theme.TREEVIEW_ODD_ROW)

    def click_column(self, col, order, bias):
        """
        Handle column click for sorting
        Clicking a column (and therefore doing a sort on it) discards multi-sort info

        Args:
            col: Column to sort by
            order: Sort order (True for descending, False for ascending)
            bias: Sort bias (stringwise or numberwise)
        """
        self.sort_columns.clear()
        self.columns_reversed.clear()
        self.sort_treeview(col, order, bias)

    def sort_treeview(self, column, order, bias):
        """
        Sort treeview by column

        Args:
            column: Column to sort by
            order: Sort order (True for descending, False for ascending)
            bias: Sort bias (stringwise or numberwise)
        """
        self._prepare_sort()
        # Cache the get_children call
        children = self.treeview.get_children('')
        # Retrieve the column's contents
        contents = [(self.treeview.set(k, column), k) for k in children]
        # For number-wise sorting, convert to integers once, beforehand
        if bias == 'numberwise':
            # Convert strings to integers and sort
            contents = [(int(val), k) for val, k in contents]
            contents.sort(key=lambda t: t[0], reverse=order)
        else:
            # For string-wise sorting, Python's default sort is string-wise
            contents.sort(reverse=order)
        # Reinsert the items into the treeview in sorted order
        for index, (val, k) in enumerate(contents):
            self.treeview.move(k, '', index)
        # Reassign alternating row-stripe tags to match the new order
        self._finish_sort()
        # Reverse the order for the next sort
        self.treeview.heading(column, command=lambda: self.sort_treeview(column, not order, bias))

    def apply_multi_sort(self):
        """
        Sort the treeview based on multiple columns

        This function sorts the rows based on the ordering stored in `self.sort_columns`.
        To achieve this, the `compare` function tries to break ties based
        each successive column in the ordering, before giving up and declaring a tie.
        """
        def compare(a, b, ordering):
            # a and b are *rows* of data (dictionaries)
            if ordering == []:
                # We have nothing left to break ties on
                return 0

            # We will try to break the tie on this column
            column_name = ordering[0]
            bias = self.column_biases[column_name]
            reverse_multiplier = -1 if self.columns_reversed[column_name] else 1

            # Retrieve the appropriate column from each row
            a_value = a[column_name]
            b_value = b[column_name]

            if bias == "stringwise":
                if a_value < b_value: return -1 * reverse_multiplier
                elif a_value > b_value: return 1 * reverse_multiplier
            elif bias == "numberwise":
                a_value, b_value = int(a_value), int(b_value)
                if a_value < b_value: return -1 * reverse_multiplier
                elif a_value > b_value: return 1 * reverse_multiplier
            else:
                raise ValueError(f"Undefined bias '{bias}'")

            # If we made it here, then the values are equal when compared
            # on the current column value. Continue with the next column in the ordering.
            return compare(a, b, ordering[1:])

        def compare_wrapper(a, b):
            (_, a) = a
            (_, b) = b
            return compare(a, b, self.sort_columns)

        self._prepare_sort()
        # Retrieve all of the rows of the dataset
        children = self.treeview.get_children('')
        rows = [
            (k,
                {
                    column_name: self.treeview.set(k, column_name)
                    for column_name in self.column_biases
                }
            )
            for k in children
        ]

        rows.sort(key = cmp_to_key(compare_wrapper))

        for (idx, (k, _)) in enumerate(rows):
            self.treeview.move(k, '', idx)
        # Reassign alternating row-stripe tags to match the new order
        self._finish_sort()

    def show_statistics(self):
        """
        Show statistics popup for selected conversation
        Invoked on double left click on any treeview listing
        """
        try:
            selection = self.treeview.item(self.treeview.selection()[0]).get('values', [])
            if len(selection) == 0:
                return
            # Treeview automated conversion problem, read StatisticsPopup comments
            # Removing prefix safeguard
            StatisticsPopup(self.controller, selection[10].replace(PREFIX, ''))
        except IndexError:
            # Miss-click / empty selection, nothing to show here
            return
