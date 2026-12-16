"""Branded start-up splash window for Quizz: Question Bank & Attempting Scoring."""
import tkinter as tk
from pathlib import Path

from Frontend.ui.widgets import FONT_BODY, FONT_HERO, get_theme

LOGO = Path(__file__).resolve().parents[1] / "Assets" / "logo.png"


class SplashScreen(tk.Toplevel):
    def __init__(self, master, on_done, delay_ms=1400):
        t = get_theme()
        super().__init__(master, bg=t["nav"])
        self.on_done = on_done
        self.overrideredirect(True)                         # no title bar
        width, height = 460, 300
        x = (self.winfo_screenwidth() - width) // 2
        y = (self.winfo_screenheight() - height) // 3
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.logo = None                                    # keep a reference, or Tk drops the image
        try:
            self.logo = tk.PhotoImage(file=str(LOGO))
            tk.Label(self, image=self.logo, bg=t["nav"]).pack(pady=(26, 8))
        except tk.TclError:                                 # logo missing: show the text only
            pass
        tk.Label(self, text="Quizz", font=FONT_HERO, bg=t["nav"], fg="white").pack()
        tk.Label(
            self,
            text="Question Bank & Attempting Scoring",
            font=("Segoe UI", 11, "bold"),
            bg=t["nav"],
            fg=t["accent"],
        ).pack(pady=(2, 6))
        tk.Label(
            self,
            text="Loading question bank & scoring engine...",
            font=FONT_BODY,
            bg=t["nav"],
            fg="#CBD5E1",
        ).pack(pady=4)
        self.after(delay_ms, self.finish)

    def finish(self):
        self.destroy()
        self.on_done()
