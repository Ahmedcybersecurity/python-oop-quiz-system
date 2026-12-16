"""Multi-theme palette manager, hover-animated buttons, cards, KPI badges, and progress bar."""
import tkinter as tk

THEMES = {
    "Royal Indigo": {
        "bg": "#F3F4F8",
        "card": "#FFFFFF",
        "card_alt": "#EEF2FF",
        "border": "#CBD5E1",
        "nav": "#1E1B4B",
        "primary": "#4F46E5",
        "primary_hover": "#4338CA",
        "secondary": "#312E81",
        "secondary_hover": "#1E1B4B",
        "success": "#059669",
        "success_hover": "#047857",
        "danger": "#E11D48",
        "danger_hover": "#BE123C",
        "text": "#0F172A",
        "muted": "#475569",
        "input_bg": "#FFFFFF",
        "input_fg": "#0F172A",
        "accent": "#F59E0B",
    },
    "Midnight Slate": {
        "bg": "#0F172A",
        "card": "#1E293B",
        "card_alt": "#263349",
        "border": "#334155",
        "nav": "#020617",
        "primary": "#6366F1",
        "primary_hover": "#4F46E5",
        "secondary": "#334155",
        "secondary_hover": "#475569",
        "success": "#10B981",
        "success_hover": "#059669",
        "danger": "#F43F5E",
        "danger_hover": "#E11D48",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "input_bg": "#0F172A",
        "input_fg": "#F8FAFC",
        "accent": "#FBBF24",
    },
    "Emerald Sage": {
        "bg": "#F1F7F5",
        "card": "#FFFFFF",
        "card_alt": "#E6F4F1",
        "border": "#BCE3DA",
        "nav": "#064E3B",
        "primary": "#0D9488",
        "primary_hover": "#0F766E",
        "secondary": "#115E59",
        "secondary_hover": "#064E3B",
        "success": "#16A34A",
        "success_hover": "#15803D",
        "danger": "#DC2626",
        "danger_hover": "#B91C1C",
        "text": "#042F2E",
        "muted": "#3F625B",
        "input_bg": "#FFFFFF",
        "input_fg": "#042F2E",
        "accent": "#D97706",
    },
}

THEME_ORDER = list(THEMES.keys())
_CURRENT_THEME = "Royal Indigo"
COLORS = dict(THEMES[_CURRENT_THEME])

FONT_HERO = ("Segoe UI", 20, "bold")
FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 11, "bold")
FONT_BODY = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)


def get_theme_name():
    return _CURRENT_THEME


def get_theme():
    return THEMES[_CURRENT_THEME]


def cycle_theme():
    global _CURRENT_THEME
    idx = (THEME_ORDER.index(_CURRENT_THEME) + 1) % len(THEME_ORDER)
    _CURRENT_THEME = THEME_ORDER[idx]
    COLORS.clear()
    COLORS.update(THEMES[_CURRENT_THEME])
    return _CURRENT_THEME


def button(parent, text, command, primary=False, variant=None, padx=14, pady=6):
    t = get_theme()
    kind = variant or ("primary" if primary else "secondary")
    bg_key = kind if kind in t else "secondary"
    hover_key = f"{bg_key}_hover" if f"{bg_key}_hover" in t else bg_key

    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=t[bg_key],
        fg="white",
        activebackground=t[hover_key],
        activeforeground="white",
        relief="flat",
        bd=0,
        padx=padx,
        pady=pady,
        font=("Segoe UI", 10, "bold") if kind == "primary" else FONT_BODY,
        cursor="hand2",
    )
    btn._variant = bg_key

    def on_enter(_e):
        cur = get_theme()
        btn.configure(bg=cur.get(f"{btn._variant}_hover", cur[btn._variant]))

    def on_leave(_e):
        cur = get_theme()
        btn.configure(bg=cur[btn._variant])

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


def recolor_button(btn):
    t = get_theme()
    v = getattr(btn, "_variant", "secondary")
    btn.configure(bg=t[v], activebackground=t.get(f"{v}_hover", t[v]), fg="white", activeforeground="white")


class ProgressBar(tk.Canvas):
    """Smooth custom Canvas progress & timer bar."""

    def __init__(self, parent, height=10):
        t = get_theme()
        super().__init__(parent, height=height, bg=t["border"], highlightthickness=0, bd=0)
        self._ratio = 0.0
        self._fill = t["primary"]
        self.bind("<Configure>", lambda _e: self._redraw())

    def set_progress(self, ratio, fill_color=None):
        self._ratio = max(0.0, min(1.0, float(ratio)))
        if fill_color:
            self._fill = fill_color
        self._redraw()

    def _redraw(self):
        t = get_theme()
        self.configure(bg=t["border"])
        self.delete("all")
        w = max(self.winfo_width(), 1)
        h = max(self.winfo_height(), 1)
        fill_w = int(w * self._ratio)
        if fill_w > 0:
            self.create_rectangle(0, 0, fill_w, h, fill=self._fill, width=0)
