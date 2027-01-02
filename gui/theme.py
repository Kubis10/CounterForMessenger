import tkinter as tk
from tkinter import ttk

from gui import icons


class Theme:
    """
    Theme interface that different theme implementations inherit.
    """
    name: str
    def apply(self, style: ttk.Style):
        raise NotImplementedError

class DefaultTheme(Theme):
    name = "default"
    TREEVIEW_EVEN_ROW = "#ffffff"
    TREEVIEW_ODD_ROW = "#f7f9fc"

    # Colors for plain tk widgets (Toplevel/Frame/Label/Listbox/Button) used in
    # popups and pages, which don't automatically pick up ttk.Style changes
    BACKGROUND = "#f3f6fb"
    FOREGROUND = "#17243a"
    LISTBOX_BG = "#ffffff"
    LISTBOX_FG = "#000000"
    LISTBOX_SELECT_BG = "#3399ff"
    LISTBOX_SELECT_FG = "#ffffff"
    BUTTON_BG = "#e8eef8"
    BUTTON_ACTIVE_BG = "#dbe6f8"
    CHART_BG = "#ffffff"
    CHART_TEXT = "#43536b"
    CHART_ACCENT = "#356be9"
    CHART_GRID = "#dbe3ef"

    def apply(self, style: ttk.Style):
        style.theme_use("clam")

        style.configure(".", background=self.BACKGROUND, foreground=self.FOREGROUND, fieldbackground="#ffffff",
                        font=("Segoe UI", 10))

        # Navigation panel and main panel styles
        style.configure("Nav.TFrame", background="#e8eef8")
        style.configure("Main.TFrame", background=self.BACKGROUND)
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Card.TLabel", background="#ffffff", foreground="#52627b", font=("Segoe UI", 9))
        style.configure("CardValue.TLabel", background="#ffffff", foreground=self.FOREGROUND,
                        font=("Segoe UI", 19, "bold"))
        style.configure("NavTitle.TLabel", background="#e8eef8", foreground=self.FOREGROUND,
                        font=("Segoe UI", 14, "bold"))
        style.configure("DashboardTitle.TLabel", background=self.BACKGROUND, foreground=self.FOREGROUND,
                        font=("Segoe UI", 20, "bold"))
        style.configure("Section.TLabel", background=self.BACKGROUND, foreground=self.FOREGROUND,
                        font=("Segoe UI", 11, "bold"))

        # Treeview selected colors
        style.configure("Custom.Treeview", rowheight=34, font=("Segoe UI", 10), borderwidth=0)
        style.map("Custom.Treeview", background=[("selected", "#356be9")], foreground=[("selected", "#ffffff")])

        # Treeview headings
        style.configure("Treeview.Heading", background="#e8eef8", foreground=self.FOREGROUND,
                        relief="flat", font=("Segoe UI", 9, "bold"), padding=(8, 8))
        style.map("Treeview.Heading", background=[("active", "#dbe6f8")])

        # Buttons
        style.configure("TButton", background="#e8eef8", foreground=self.FOREGROUND, padding=(12, 8), relief="flat", borderwidth=0)
        style.map("TButton",
                  background=[("active", "#dbe6f8"),
                              ("pressed", "#c7d8f6")
                  ],
                  foreground=[("disabled", "#888888")
                  ]
        )
        style.configure("Nav.TButton", background="#e8eef8", foreground=self.FOREGROUND, anchor="w",
                        padding=(12, 10), relief="flat", borderwidth=0)
        style.map("Nav.TButton", background=[("active", "#dbe6f8"), ("pressed", "#c7d8f6")])
        style.configure("Primary.TButton", background="#356be9", foreground="#ffffff", padding=(14, 10),
                        relief="flat", borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#2459d0"), ("pressed", "#1e4eb9")])

        # Entry widgets
        style.configure("TEntry", fieldbackground="#ffffff", foreground="#000000", insertcolor="#000000")
        style.configure("Dashboard.TEntry", padding=(9, 7))
        style.configure("TCombobox", fieldbackground="#ffffff", foreground=self.FOREGROUND,
                        background="#e8eef8", arrowcolor=self.FOREGROUND, padding=(6, 6))
        style.map("TCombobox", fieldbackground=[("readonly", "#ffffff")],
                  foreground=[("readonly", self.FOREGROUND)])

        # Custom labels (like your title labels)
        style.configure("Custom.TLabel", foreground='#232323', font=('Arial', 15))


class DarkTheme(Theme):
    name = "dark"
    TREEVIEW_EVEN_ROW = "#0d1117"
    TREEVIEW_ODD_ROW = "#161b22"

    # Colors for plain tk widgets (Toplevel/Frame/Label/Listbox/Button) used in
    # popups and pages, which don't automatically pick up ttk.Style changes
    BACKGROUND = "#0d1117"
    FOREGROUND = "#c9d1d9"
    LISTBOX_BG = "#161b22"
    LISTBOX_FG = "#c9d1d9"
    LISTBOX_SELECT_BG = "#1f6feb"
    LISTBOX_SELECT_FG = "#ffffff"
    BUTTON_BG = "#161b22"
    BUTTON_ACTIVE_BG = "#30363d"
    CHART_BG = "#161b22"
    CHART_TEXT = "#c9d1d9"
    CHART_ACCENT = "#79a7ff"
    CHART_GRID = "#303b4b"

    def apply(self, style: ttk.Style):
        style.theme_use("clam")

        style.configure(".", background="#0d1117", foreground="#c9d1d9", fieldbackground="#161b22",
                        font=("Segoe UI", 10))

        style.configure("Nav.TFrame", background="#161b22")
        style.configure("Main.TFrame", background="#0d1117")
        style.configure("Top_Bar.TFrame", background="#00002a")
        style.configure("Card.TFrame", background="#161b22")
        style.configure("Card.TLabel", background="#161b22", foreground="#a7b6c8", font=("Segoe UI", 9))
        style.configure("CardValue.TLabel", background="#161b22", foreground="#f2f6fc",
                        font=("Segoe UI", 19, "bold"))
        style.configure("NavTitle.TLabel", background="#161b22", foreground="#f2f6fc",
                        font=("Segoe UI", 14, "bold"))
        style.configure("DashboardTitle.TLabel", background="#0d1117", foreground="#f2f6fc",
                        font=("Segoe UI", 20, "bold"))
        style.configure("Section.TLabel", background="#0d1117", foreground="#f2f6fc",
                        font=("Segoe UI", 11, "bold"))

        style.configure("Custom.Treeview", rowheight=34, font=("Segoe UI", 10), borderwidth=0)
        style.map("Custom.Treeview", background=[("selected", "#1f6feb")], foreground=[("selected", "#ffffff")])

        style.configure("Treeview.Heading", background="#161b22", foreground="#c9d1d9",
                        relief="flat", font=("Segoe UI", 10, "bold"), padding=(4, 6))

        style.map("Treeview.Heading", background=[("active", "#30363d")])

        style.configure("TButton", background="#161b22", foreground="#c9d1d9", padding=(14, 10), relief="flat", borderwidth=0)
        style.configure("Nav.TButton", background="#161b22", foreground="#c9d1d9", anchor="w",
                        padding=(12, 10), relief="flat", borderwidth=0)
        style.map("Nav.TButton", background=[("active", "#30363d"), ("pressed", "#1f6feb")])
        style.configure("Primary.TButton", background="#1f6feb", foreground="#ffffff", padding=(14, 10),
                        relief="flat", borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#388bfd"), ("pressed", "#1a5dcc")])

        style.configure("Custom.TLabel", foreground='#ffffff', font=('Arial', 15))

        style.map("TButton",
            background=[
                ("active", "#30363d"),
                ("pressed", "#1f6feb")
            ],
            foreground=[
                ("disabled", "#8b949e")
            ]
        )
        style.configure("TEntry", fieldbackground="#161b22", foreground="#c9d1d9", insertcolor="#c9d1d9")
        style.configure("Dashboard.TEntry", padding=(9, 7))
        style.configure("TCombobox", fieldbackground="#161b22", foreground="#c9d1d9",
                        background="#30363d", arrowcolor="#c9d1d9", padding=(6, 6))
        style.map("TCombobox", fieldbackground=[("readonly", "#161b22")],
                  foreground=[("readonly", "#c9d1d9")])


class ThemeManager:
    """
    Stores information of the application gui (images, style, current theme, available themes)
    and manages their state based on the preferred theme
    """

    def __init__(self):
        self.style = ttk.Style()
        self.themes: dict[str, Theme] = {}
        self._images = {}
        self.current_theme: str | None = None

    def register(self, theme: Theme):
        self.themes[theme.name] = theme

    def _load_images(self):
        self._images.clear()
        theme = self.current_theme

        if theme is None or theme not in icons.ICON_PATHS:
            raise ValueError(f"No icon paths configured for theme '{theme}'")

        for key, path in icons.ICON_PATHS[self.current_theme].items():
            try:
                self._images[key] = tk.PhotoImage(file=path)
            except tk.TclError as e:
                raise RuntimeError(f"Failed to load icon '{key}' from path '{path}': {e}") from e

    def apply(self, name: str):
        if name not in self.themes:
            raise ValueError(f"Theme '{name}' is not registered")
        self.themes[name].apply(self.style)
        self.current_theme = name
        self._load_images()

    def get_icon(self, name: str) -> tk.PhotoImage:
        """
        Retrieve an icon by name.
        If the icon is not available (e.g. theme not applied yet or invalid name),
        return a small placeholder image instead of raising KeyError.
        """
        try:
            return self._images[name]
        except KeyError:
            # Lazily create and cache a placeholder image to avoid repeated allocations.
            placeholder_key = "_placeholder"
            placeholder = self._images.get(placeholder_key)
            if placeholder is None:
                placeholder = tk.PhotoImage(width=1, height=1)
                self._images[placeholder_key] = placeholder
            return placeholder
