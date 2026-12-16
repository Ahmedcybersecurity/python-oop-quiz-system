"""Main window for Quizz: Question Bank & Attempting Scoring with live theme switching."""
import tkinter as tk
from tkinter import messagebox

from Backend.models.errors import InvalidInput
from Backend.services.quiz_service import QuizService
from Frontend.screens.home import HomeScreen
from Frontend.screens.questions import QuestionsScreen
from Frontend.screens.quiz import QuizScreen
from Frontend.screens.review import ReviewScreen
from Frontend.splash import SplashScreen
from Frontend.ui.widgets import FONT_BODY, FONT_SUBTITLE, button, cycle_theme, get_theme, get_theme_name, recolor_button


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        t = get_theme()
        self.title("Quizz — Question Bank & Attempting Scoring")
        self.geometry("1000x710")
        self.minsize(880, 600)
        self.configure(bg=t["bg"])
        self.quiz = QuizService()
        self.withdraw()                                     # hidden until the splash screen closes
        SplashScreen(self, on_done=self.start)

    def start(self):
        t = get_theme()
        self.status = tk.StringVar(value="Ready")

        # Top Branded Header Bar
        self.topbar = tk.Frame(self, bg=t["nav"], padx=16, pady=10)
        self.topbar.pack(side="top", fill="x")

        brand_box = tk.Frame(self.topbar, bg=t["nav"])
        brand_box.pack(side="left")
        self.brand_title = tk.Label(brand_box, text="Quizz", font=("Segoe UI", 14, "bold"), bg=t["nav"], fg="white")
        self.brand_title.pack(side="left")
        self.brand_sub = tk.Label(
            brand_box,
            text="  |  Question Bank & Attempting Scoring",
            font=FONT_BODY,
            bg=t["nav"],
            fg=t["accent"],
        )
        self.brand_sub.pack(side="left")
        self._brand_box = brand_box

        # Navigation & Theme Toggle
        nav_right = tk.Frame(self.topbar, bg=t["nav"])
        nav_right.pack(side="right")
        self._nav_right = nav_right
        self.nav_buttons = []
        for name, text in (
            ("home", "Dashboard"),
            ("questions", "Question Bank"),
            ("quiz", "Attempt Quiz"),
            ("review", "Scoring & Board"),
        ):
            b = button(nav_right, text, lambda n=name: self.show(n), variant="primary" if name == "quiz" else "secondary", padx=12, pady=5)
            b.pack(side="left", padx=4)
            self.nav_buttons.append(b)

        self.theme_btn = button(nav_right, f"Theme: {get_theme_name()}", self.switch_theme, variant="secondary", padx=10, pady=5)
        self.theme_btn.pack(side="left", padx=(10, 0))

        # Status Bar
        self.status_bar = tk.Label(
            self,
            textvariable=self.status,
            anchor="w",
            bg=t["nav"],
            fg="white",
            font=FONT_BODY,
            padx=14,
            pady=4,
        )
        self.status_bar.pack(side="bottom", fill="x")

        # Main Screen Container
        self.body = tk.Frame(self, bg=t["bg"])
        self.body.pack(side="top", fill="both", expand=True)
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=1)

        self.screens = {
            "home": HomeScreen(self.body, self),
            "questions": QuestionsScreen(self.body, self),
            "quiz": QuizScreen(self.body, self),
            "review": ReviewScreen(self.body, self),
        }
        for screen in self.screens.values():
            screen.grid(row=0, column=0, sticky="nsew")

        self.deiconify()
        self.notify(self.safe(self.quiz.start) or "Ready")  # load the saved file or the sample data
        self.show("home")

    def switch_theme(self):
        new_name = cycle_theme()
        self.theme_btn.configure(text=f"Theme: {new_name}")
        self.apply_theme()
        for screen in self.screens.values():
            if hasattr(screen, "apply_theme"):
                screen.apply_theme()
        self.notify(f"Switched theme to {new_name}")

    def apply_theme(self):
        t = get_theme()
        self.configure(bg=t["bg"])
        self.topbar.configure(bg=t["nav"])
        self._brand_box.configure(bg=t["nav"])
        self._nav_right.configure(bg=t["nav"])
        self.brand_title.configure(bg=t["nav"], fg="white")
        self.brand_sub.configure(bg=t["nav"], fg=t["accent"])
        self.status_bar.configure(bg=t["nav"], fg="white")
        self.body.configure(bg=t["bg"])
        for b in self.nav_buttons:
            recolor_button(b)
        recolor_button(self.theme_btn)

    def show(self, name, **kwargs):
        screen = self.screens[name]
        if hasattr(screen, "on_show"):
            screen.on_show(**kwargs)                        # refresh the data each time a screen opens
        screen.tkraise()

    def notify(self, message):
        self.status.set(message)

    def safe(self, action):                                 # shows errors in a popup instead of crashing
        try:
            return action()
        except (InvalidInput, OSError, KeyError, ValueError) as err:
            messagebox.showerror("Problem", str(err))
            return None
