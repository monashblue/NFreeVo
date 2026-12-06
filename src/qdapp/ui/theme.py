"""NFreeVo visual tokens and Qt stylesheet.

Keep this module dependency-light and preserve the legacy theme API.

Token notes (contrast measured against WCAG 2.x, see tests/unit/test_theme.py):
- accent        : brand blue. Borders and focus only, never behind or as text.
- accent_fill   : solid fill for primary buttons and selected rows, paired with on_accent.
- accent_text   : accent used as text (selected tab, links), AA on surface and stack.
- border        : soft separators between panels (decorative).
- border_strong : edges of inputs, buttons and scrollbar handles (3:1 on surface).
"""
from copy import deepcopy

PALETTE = {
    "blue": "#168BFA", "indigo": "#3738B8", "violet": "#A58AF5",
    "light_blue": "#46C6F5", "glass_white": "#F4F6FF", "navy": "#1B1F3B",
}

LIGHT = {
    "bg": PALETTE["glass_white"], "surface": "#FFFFFF", "text": PALETTE["navy"],
    "muted": "#5B6780", "accent": PALETTE["blue"], "border": "#DCE4F2",
    "stack": "#EAF0FA", "accent_hover": "#0876DF", "accent_soft": "#E7F2FF",
    "panel": "#FFFFFF", "shadow": "#1B1F3B",
    "accent_fill": "#0A6CD0", "accent_fill_hover": "#0858AD", "on_accent": "#FFFFFF",
    "accent_text": "#0B63BE", "border_strong": "#8190AE",
}
DARK = {
    "bg": "#151A31", "surface": "#202744", "text": "#F4F6FF",
    "muted": "#B6C1DC", "accent": PALETTE["light_blue"], "border": "#3B4668",
    "stack": "#1B223D", "accent_hover": "#79D8FA", "accent_soft": "#263B5B",
    "panel": "#202744", "shadow": "#080D20",
    "accent_fill": PALETTE["light_blue"], "accent_fill_hover": "#79D8FA",
    "on_accent": "#10162B", "accent_text": PALETTE["light_blue"],
    "border_strong": "#6F7EA6",
}

CODE_COLORS = [
    ("Kuning", "#F6E7A6", "#5C5018"), ("Hijau", "#CBE5C0", "#2F5233"),
    ("Biru", "#C6DDF0", "#234A66"), ("Merah muda", "#F3CDD3", "#6B2F3C"),
    ("Jingga", "#F7D7B5", "#6A401D"), ("Ungu", "#DDD0EC", "#4A3A66"),
]
DARK_CODE = {light: dark for _, light, dark in CODE_COLORS}

# Text drawn on top of coding highlights in the reader. The dark-theme highlight
# colors (DARK_CODE) are deep shades, so the text must be light there.
READER_INK = {"light": "#1F2421", "dark": "#F4F6FF"}
READER_UNDERLINE = {"light": "#333333", "dark": "#C9D3EA"}

# Spacing uses a 4 px base; radius values are intentionally restrained.
SPACE = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24}
RADIUS = {"sm": 6, "md": 9, "lg": 12}

FONT_STACK = '"Segoe UI", "Noto Sans", "Helvetica Neue", sans-serif'


def stylesheet(theme):
    """Return the shared stylesheet for existing Qt widgets."""
    t = {**LIGHT, **theme}
    r_sm, r_md = RADIUS["sm"], RADIUS["md"]
    return f"""
    QMainWindow, QDialog, QWidget {{
        background: {t['bg']};
        color: {t['text']};
        font-family: {FONT_STACK};
        font-size: 10pt;
    }}
    QLabel {{ background: transparent; }}
    QWidget#nfreevoPlain {{ background: transparent; }}

    /* Menus */
    QMenuBar {{ background: {t['bg']}; border: 0; padding: 2px 6px; }}
    QMenuBar::item {{ background: transparent; padding: 5px 10px; border-radius: 5px; }}
    QMenuBar::item:selected {{ background: {t['accent_soft']}; }}
    QMenu {{
        background: {t['surface']}; border: 1px solid {t['border']};
        border-radius: {r_sm}px; padding: 4px;
    }}
    QMenu::item {{ padding: 6px 24px; border-radius: 5px; background: transparent; }}
    QMenu::item:selected {{ background: {t['accent_soft']}; color: {t['text']}; }}
    QMenu::item:disabled {{ color: {t['muted']}; }}
    QMenu::separator {{ height: 1px; background: {t['border']}; margin: 4px 8px; }}

    /* Inputs */
    QLineEdit, QComboBox, QPlainTextEdit, QTextEdit {{
        background: {t['surface']};
        color: {t['text']};
        border: 1px solid {t['border_strong']};
        border-radius: {r_sm}px;
        padding: 6px 8px;
        selection-background-color: {t['accent_fill']};
        selection-color: {t['on_accent']};
    }}
    QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QTextEdit:focus {{
        border: 1px solid {t['accent_text']};
    }}
    QLineEdit:disabled, QComboBox:disabled {{ color: {t['muted']}; background: {t['stack']}; }}

    /* Item views (standalone, as in dialogs) */
    QTreeWidget, QListWidget, QTableWidget {{
        background: {t['surface']};
        color: {t['text']};
        border: 1px solid {t['border_strong']};
        border-radius: {r_sm}px;
        padding: 4px;
        selection-background-color: {t['accent_fill']};
        selection-color: {t['on_accent']};
    }}
    QTreeWidget:focus, QListWidget:focus, QTableWidget:focus {{
        border: 1px solid {t['accent_text']};
    }}
    QTreeWidget::item, QListWidget::item {{ padding: 3px 4px; border-radius: 4px; }}
    QTreeWidget::item:selected, QListWidget::item:selected {{
        background: {t['accent_fill']}; color: {t['on_accent']};
    }}
    QTreeWidget::item:hover:!selected, QListWidget::item:hover:!selected {{
        background: {t['accent_soft']};
    }}
    QHeaderView::section {{
        background: {t['stack']}; color: {t['muted']}; font-weight: 600;
        border: 0; border-bottom: 1px solid {t['border']}; padding: 6px 8px;
    }}

    /* Buttons */
    QPushButton {{
        background: {t['surface']};
        color: {t['text']};
        border: 1px solid {t['border_strong']};
        border-radius: {r_sm}px;
        padding: 6px 14px;
        min-height: 20px;
    }}
    QPushButton:hover {{ border-color: {t['accent_text']}; background: {t['accent_soft']}; }}
    QPushButton:pressed {{ background: {t['stack']}; }}
    QPushButton:focus {{ border: 1px solid {t['accent_text']}; background: {t['accent_soft']}; }}
    QPushButton:disabled {{
        color: {t['muted']}; background: {t['stack']}; border-color: {t['border']};
    }}
    QPushButton[variant="primary"] {{
        background: {t['accent_fill']}; color: {t['on_accent']};
        border: 1px solid {t['accent_fill']}; font-weight: 600;
    }}
    QPushButton[variant="primary"]:hover,
    QPushButton[variant="primary"]:focus {{
        background: {t['accent_fill_hover']}; border-color: {t['accent_fill_hover']};
    }}
    QPushButton[variant="primary"]:pressed {{ background: {t['accent_fill_hover']}; }}
    QPushButton[variant="primary"]:disabled {{
        background: {t['stack']}; color: {t['muted']}; border-color: {t['border']};
    }}
    QPushButton[variant="compact"] {{ padding: 3px 9px; min-height: 18px; }}

    /* Tabs: underline style, no second frame inside the inspector card */
    QTabWidget::pane {{ background: transparent; border: 0; top: 0; }}
    QTabBar {{ background: transparent; }}
    QTabBar::tab {{
        background: transparent; color: {t['muted']};
        padding: 7px 12px; margin-right: 2px;
        border: 0; border-bottom: 2px solid transparent;
    }}
    QTabBar::tab:hover:!selected {{ color: {t['text']}; }}
    QTabBar::tab:selected {{
        color: {t['accent_text']}; font-weight: 600;
        border-bottom: 2px solid {t['accent_text']};
    }}

    QSplitter::handle {{ background: transparent; }}
    QStatusBar {{ background: {t['bg']}; color: {t['muted']}; }}
    QStatusBar::item {{ border: 0; }}
    QToolTip {{
        background: {t['surface']}; color: {t['text']};
        border: 1px solid {t['border_strong']}; padding: 5px;
    }}

    /* Scrollbars */
    QScrollBar:vertical {{ background: transparent; width: 12px; margin: 0; }}
    QScrollBar:horizontal {{ background: transparent; height: 12px; margin: 0; }}
    QScrollBar::handle:vertical {{
        background: {t['border_strong']}; border-radius: 4px; min-height: 28px; margin: 2px;
    }}
    QScrollBar::handle:horizontal {{
        background: {t['border_strong']}; border-radius: 4px; min-width: 28px; margin: 2px;
    }}
    QScrollBar::handle:hover {{ background: {t['accent_text']}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

    /* Reusable surfaces */
    QFrame#nfreevoPanel {{
        background: {t['panel']}; border: 1px solid {t['border']};
        border-radius: {r_md}px;
    }}
    QWidget#nfreevoSidebar, QWidget#nfreevoWorkspace, QWidget#nfreevoInspector {{
        background: {t['surface']}; border: 1px solid {t['border']};
        border-radius: {r_md}px;
    }}
    /* Lists inside cards are inset regions, not boxes inside boxes */
    QWidget#nfreevoSidebar QTreeWidget, QWidget#nfreevoSidebar QListWidget,
    QWidget#nfreevoInspector QListWidget {{
        background: {t['stack']}; border: 0; border-radius: {r_sm}px;
    }}
    QWidget#nfreevoSidebar QHeaderView::section {{ background: {t['stack']}; }}
    QPlainTextEdit#nfreevoReader {{
        background: {t['surface']}; border: 0; border-radius: 0; padding: 0;
    }}
    QFrame#nfreevoDivider {{ background: {t['border']}; border: 0; max-height: 1px; min-height: 1px; }}

    /* Typography roles */
    QLabel#nfreevoSection {{ color: {t['text']}; font-size: 10pt; font-weight: 600; }}
    QLabel#nfreevoBrand {{ color: {t['text']}; font-size: 16pt; font-weight: 700; }}
    QLabel#nfreevoTagline {{ color: {t['muted']}; font-size: 8pt; }}
    QLabel#nfreevoDocTitle {{ color: {t['text']}; font-size: 11pt; font-weight: 600; }}
    QLabel#nfreevoMuted {{ color: {t['muted']}; }}
    QLabel#nfreevoProjectLabel {{
        color: {t['muted']}; background: {t['stack']};
        border: 1px solid {t['border']}; border-radius: {r_sm}px;
        padding: 5px 10px;
    }}
    QLabel#importWarning {{
        background: {t['stack']}; border: 1px solid {t['border']};
        border-radius: {r_sm}px; padding: 6px 10px;
    }}
    """


def theme_copy(name="light"):
    """Return an independent theme dictionary for safe per-window use."""
    return deepcopy(DARK if name == "dark" else LIGHT)
