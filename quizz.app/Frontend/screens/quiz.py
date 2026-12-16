"""Interactive Quiz Attempting & Scoring screen with Exam/Practice modes, timer bar, and keyboard shortcuts."""
import random
import time
import tkinter as tk
from tkinter import ttk

from Backend.models.errors import InvalidInput
from Frontend.ui.widgets import FONT_BODY, FONT_SMALL, FONT_SUBTITLE, FONT_TITLE, ProgressBar, button, get_theme, recolor_button


class QuizScreen(tk.Frame):
    QUESTION_SECONDS = 30

    def __init__(self, parent, app):
        t = get_theme()
        super().__init__(parent, bg=t["bg"], padx=22, pady=14)
        self.app = app
        self._active_questions = []
        self._answers = []
        self._q_index = 0
        self._timer_id = None
        self._remaining = self.QUESTION_SECONDS
        self._started_at = 0.0
        self._mcq_mapping = {}                              # displayed_idx -> original_1based_idx
        self._practice_checked = False
        self._themed_frames = []
        self._themed_labels = []
        self._buttons = []

        header = tk.Frame(self, bg=t["bg"])
        header.pack(fill="x", pady=(0, 8))
        self._themed_frames.append((header, "bg"))
        h_lbl = tk.Label(header, text="Attempt Quiz & Live Scoring", font=FONT_TITLE, bg=t["bg"], fg=t["text"])
        h_lbl.pack(side="left")
        self._themed_labels.append((h_lbl, "bg", "text"))
        hint = tk.Label(header, text="Shortcuts: [1-4] Option  |  [T/F] True/False  |  [Enter] Next  |  [S] Skip", font=FONT_SMALL, bg=t["bg"], fg=t["muted"])
        hint.pack(side="right")
        self._themed_labels.append((hint, "bg", "muted"))

        # Quiz Setup Card
        setup = tk.Frame(self, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=14, pady=10)
        setup.pack(fill="x", pady=(0, 10))
        self._themed_frames.append((setup, "card"))

        row1 = tk.Frame(setup, bg=t["card"])
        row1.pack(fill="x")
        self._themed_frames.append((row1, "card"))

        for lbl_txt, attr, default, width in [
            ("Student:", "name_var", "Student", 18),
        ]:
            l1 = tk.Label(row1, text=lbl_txt, font=FONT_BODY, bg=t["card"], fg=t["text"])
            l1.pack(side="left")
            self._themed_labels.append((l1, "card", "text"))
            self.name_var = tk.StringVar(value=default)
            self.name_entry = tk.Entry(row1, textvariable=self.name_var, width=width, font=FONT_BODY, bg=t["input_bg"], fg=t["input_fg"])
            self.name_entry.pack(side="left", padx=(4, 12))

        l_cat = tk.Label(row1, text="Category:", font=FONT_BODY, bg=t["card"], fg=t["text"])
        l_cat.pack(side="left")
        self._themed_labels.append((l_cat, "card", "text"))
        self.cat_var = tk.StringVar(value="All")
        self.cat_combo = ttk.Combobox(row1, textvariable=self.cat_var, values=["All"], state="readonly", width=13)
        self.cat_combo.pack(side="left", padx=(4, 12))

        l_diff = tk.Label(row1, text="Difficulty:", font=FONT_BODY, bg=t["card"], fg=t["text"])
        l_diff.pack(side="left")
        self._themed_labels.append((l_diff, "card", "text"))
        self.diff_var = tk.StringVar(value="All")
        self.diff_combo = ttk.Combobox(row1, textvariable=self.diff_var, values=["All", "Easy", "Medium", "Hard"], state="readonly", width=10)
        self.diff_combo.pack(side="left", padx=(4, 12))

        l_mode = tk.Label(row1, text="Mode:", font=FONT_BODY, bg=t["card"], fg=t["text"])
        l_mode.pack(side="left")
        self._themed_labels.append((l_mode, "card", "text"))
        self.mode_var = tk.StringVar(value="Exam")
        self.mode_combo = ttk.Combobox(row1, textvariable=self.mode_var, values=["Exam", "Practice"], state="readonly", width=10)
        self.mode_combo.pack(side="left", padx=4)

        row2 = tk.Frame(setup, bg=t["card"])
        row2.pack(fill="x", pady=(8, 0))
        self._themed_frames.append((row2, "card"))

        l_lim = tk.Label(row2, text="Questions:", font=FONT_BODY, bg=t["card"], fg=t["text"])
        l_lim.pack(side="left")
        self._themed_labels.append((l_lim, "card", "text"))
        self.limit_var = tk.StringVar(value="All")
        ttk.Combobox(row2, textvariable=self.limit_var, values=["All", "3", "5", "10"], state="readonly", width=6).pack(side="left", padx=(4, 12))

        self.shuffle_var = tk.BooleanVar(value=True)
        self.shuffle_opts_var = tk.BooleanVar(value=True)
        self.timer_var = tk.BooleanVar(value=True)
        self._checks = []
        for txt, var in [
            ("Shuffle Questions", self.shuffle_var),
            ("Shuffle MCQ Options", self.shuffle_opts_var),
            ("30s Timer", self.timer_var),
        ]:
            cb = tk.Checkbutton(
                row2, text=txt, variable=var, bg=t["card"], fg=t["text"],
                selectcolor=t["card"], activebackground=t["card"], font=FONT_BODY
            )
            cb.pack(side="left", padx=(0, 10))
            self._checks.append(cb)

        start_btn = button(row2, "Start Quiz Attempt", lambda: self.app.safe(self.start_quiz), variant="primary", padx=14, pady=5)
        start_btn.pack(side="right")
        self._buttons.append(start_btn)

        # Question Stage Card
        self.card = tk.Frame(self, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=20, pady=16)
        self.card.pack(fill="both", expand=True)
        self._themed_frames.append((self.card, "card"))

        top_info = tk.Frame(self.card, bg=t["card"])
        top_info.pack(fill="x")
        self._themed_frames.append((top_info, "card"))

        self.progress_var = tk.StringVar(value="Select your mode & filters above, then click 'Start Quiz Attempt'.")
        p_lbl = tk.Label(top_info, textvariable=self.progress_var, font=FONT_SUBTITLE, bg=t["card"], fg=t["primary"])
        p_lbl.pack(side="left")
        self._themed_labels.append((p_lbl, "card", "primary"))

        self.clock_var = tk.StringVar(value="")
        self.clock_lbl = tk.Label(top_info, textvariable=self.clock_var, font=("Segoe UI", 11, "bold"), bg=t["card"], fg=t["danger"])
        self.clock_lbl.pack(side="right")

        self.timer_bar = ProgressBar(self.card, height=8)
        self.timer_bar.pack(fill="x", pady=(8, 12))

        self.q_label = tk.Label(
            self.card, text="", font=("Segoe UI", 13, "bold"), bg=t["card"], fg=t["text"],
            wraplength=860, justify="left"
        )
        self.q_label.pack(anchor="w", pady=(4, 12))
        self._themed_labels.append((self.q_label, "card", "text"))

        self.options_frame = tk.Frame(self.card, bg=t["card"])
        self.options_frame.pack(fill="both", expand=True)
        self._themed_frames.append((self.options_frame, "card"))
        self.answer_var = tk.StringVar()

        self.feedback_lbl = tk.Label(self.card, text="", font=FONT_BODY, bg=t["card"], fg=t["success"], wraplength=860, justify="left")
        self.feedback_lbl.pack(anchor="w", pady=(6, 6))

        self.nav_bar = tk.Frame(self.card, bg=t["card"])
        self.nav_bar.pack(fill="x", pady=(8, 0))
        self._themed_frames.append((self.nav_bar, "card"))

        self.skip_btn = button(self.nav_bar, "Skip (0 marks)", self.skip_question, variant="secondary")
        self.check_btn = button(self.nav_bar, "Check Answer", self.check_practice_answer, variant="success")
        self.next_btn = button(self.nav_bar, "Next ->", self.next_question, variant="primary")
        self._buttons.extend([self.skip_btn, self.check_btn, self.next_btn])

        self.bind_all("<Key>", self._on_keypress)

    def apply_theme(self):
        t = get_theme()
        self.configure(bg=t["bg"])
        for frm, key in self._themed_frames:
            frm.configure(bg=t[key])
            if key == "card":
                frm.configure(highlightbackground=t["border"])
        for lbl, bg_k, fg_k in self._themed_labels:
            lbl.configure(bg=t[bg_k], fg=t[fg_k])
        self.name_entry.configure(bg=t["input_bg"], fg=t["input_fg"])
        for cb in self._checks:
            cb.configure(bg=t["card"], fg=t["text"], selectcolor=t["card"], activebackground=t["card"])
        self.clock_lbl.configure(bg=t["card"])
        self.feedback_lbl.configure(bg=t["card"])
        for b in self._buttons:
            recolor_button(b)
        if self._active_questions:
            self._render_question()

    def on_show(self, **_kwargs):
        self._stop_timer()
        self.cat_combo["values"] = self.app.quiz.bank.categories()
        if self.cat_var.get() not in self.cat_combo["values"]:
            self.cat_var.set("All")
        self._reset_card()

    def _reset_card(self):
        self._active_questions = []
        self.progress_var.set("Select your mode & filters above, then click 'Start Quiz Attempt'.")
        self.clock_var.set("")
        self.timer_bar.set_progress(0.0)
        self.q_label.config(text="")
        self.feedback_lbl.config(text="")
        for child in self.options_frame.winfo_children():
            child.destroy()
        self.skip_btn.pack_forget()
        self.check_btn.pack_forget()
        self.next_btn.pack_forget()

    def start_quiz(self):
        name = self.name_var.get().strip()
        if not name:
            raise InvalidInput("Please enter a student name before starting.")
        limit_raw = self.limit_var.get()
        limit = int(limit_raw) if limit_raw.isdigit() else None
        questions = self.app.quiz.bank.get_quiz_set(
            category=self.cat_var.get(),
            difficulty=self.diff_var.get(),
            shuffle=self.shuffle_var.get(),
            limit=limit,
        )
        if not questions:
            raise InvalidInput("No questions match the selected Category & Difficulty.")
        self._active_questions = questions
        self._answers = [""] * len(questions)
        self._q_index = 0
        self._started_at = time.perf_counter()
        self.skip_btn.pack(side="left")
        if self.mode_var.get() == "Practice":
            self.check_btn.pack(side="right", padx=(8, 0))
        self.next_btn.pack(side="right")
        self._render_question()

    def _render_question(self):
        self._stop_timer()
        self._practice_checked = False
        t = get_theme()
        q = self._active_questions[self._q_index]
        mode = self.mode_var.get()
        penalty_note = "-0.25x penalty" if mode == "Exam" else "Practice (0 penalty)"
        self.progress_var.set(
            f"Question {self._q_index + 1}/{len(self._active_questions)}  •  {q.category} [{q.difficulty}]  •  {q.marks} mark(s)  •  {penalty_note}"
        )
        self.q_label.config(text=q.text)
        self.feedback_lbl.config(text="")
        self.next_btn.config(text="Finish & Score" if self._q_index == len(self._active_questions) - 1 else "Next ->")

        for child in self.options_frame.winfo_children():
            child.destroy()
        self.answer_var.set("")
        self._mcq_mapping.clear()

        if q.code == "MCQ":
            indexed_opts = list(enumerate(q.options, start=1))
            if self.shuffle_opts_var.get():
                random.shuffle(indexed_opts)
            for disp_idx, (orig_idx, opt_text) in enumerate(indexed_opts, start=1):
                self._mcq_mapping[str(disp_idx)] = str(orig_idx)
                tk.Radiobutton(
                    self.options_frame,
                    text=f"  {disp_idx})  {opt_text}",
                    variable=self.answer_var,
                    value=str(orig_idx),
                    bg=t["card"],
                    fg=t["text"],
                    selectcolor=t["card"],
                    activebackground=t["card"],
                    activeforeground=t["primary"],
                    font=("Segoe UI", 11),
                    anchor="w",
                ).pack(fill="x", pady=5)
        elif q.code == "TF":
            for val in ("True", "False"):
                tk.Radiobutton(
                    self.options_frame,
                    text=f"  {val}",
                    variable=self.answer_var,
                    value=val,
                    bg=t["card"],
                    fg=t["text"],
                    selectcolor=t["card"],
                    activebackground=t["card"],
                    activeforeground=t["primary"],
                    font=("Segoe UI", 11),
                    anchor="w",
                ).pack(fill="x", pady=5)
        else:
            tk.Label(self.options_frame, text="Type your answer below:", font=FONT_BODY, bg=t["card"], fg=t["muted"]).pack(anchor="w")
            entry = tk.Entry(
                self.options_frame, textvariable=self.answer_var, font=("Segoe UI", 12), width=42,
                bg=t["input_bg"], fg=t["input_fg"], insertbackground=t["text"]
            )
            entry.pack(anchor="w", pady=8)
            entry.focus_set()

        if self.timer_var.get():
            self._remaining = self.QUESTION_SECONDS
            self._tick()
        else:
            self.clock_var.set("Untimed Mode")
            self.timer_bar.set_progress((self._q_index + 1) / len(self._active_questions), t["primary"])

    def _tick(self):
        t = get_theme()
        self.clock_var.set(f"Time left: {self._remaining}s")
        ratio = self._remaining / self.QUESTION_SECONDS
        color = t["success"] if self._remaining > 10 else (t["accent"] if self._remaining > 5 else t["danger"])
        self.clock_lbl.configure(fg=color)
        self.timer_bar.set_progress(ratio, color)
        if self._remaining <= 0:
            self.next_question()
            return
        self._remaining -= 1
        self._timer_id = self.after(1000, self._tick)

    def _stop_timer(self):
        if self._timer_id is not None:
            self.after_cancel(self._timer_id)
            self._timer_id = None

    def check_practice_answer(self):
        if not self._active_questions:
            return
        t = get_theme()
        q = self._active_questions[self._q_index]
        raw = self.answer_var.get().strip()
        if not raw:
            self.feedback_lbl.configure(text="Select or enter an answer first to check it.", fg=t["accent"])
            return
        try:
            is_right = q.check(raw)
        except Exception:
            is_right = False
        exp = f"  Explanation: {q.explanation}" if q.explanation else ""
        if is_right:
            self.feedback_lbl.configure(text=f"Correct! (+{q.marks} marks){exp}", fg=t["success"])
        else:
            corr = q.options[q.correct - 1] if q.code == "MCQ" else q.correct
            self.feedback_lbl.configure(text=f"Incorrect. Correct answer: {corr}.{exp}", fg=t["danger"])
        self._practice_checked = True

    def skip_question(self):
        self._answers[self._q_index] = ""
        self._advance()

    def next_question(self):
        self._answers[self._q_index] = self.answer_var.get().strip()
        self._advance()

    def _advance(self):
        self._stop_timer()
        if self._q_index + 1 < len(self._active_questions):
            self._q_index += 1
            self._render_question()
        else:
            elapsed = time.perf_counter() - self._started_at
            mode = self.mode_var.get()
            result = self.app.safe(
                lambda: self.app.quiz.take_quiz(
                    self.name_var.get(),
                    self._answers,
                    questions=self._active_questions,
                    duration_sec=elapsed,
                    mode=mode,
                )
            )
            self._reset_card()
            if result is not None:
                self.app.notify(f"Scored {result.name}: {result.score}/{result.total} ({result.percent}%)")
                self.app.show("review", result=result)

    def _on_keypress(self, event):
        if not self._active_questions:
            return
        # Avoid hijacking typing inside FITB or student name Entry
        if isinstance(self.focus_get(), tk.Entry):
            if event.keysym == "Return":
                self.next_question()
            return
        q = self._active_questions[self._q_index]
        ch = event.char.lower()
        if q.code == "MCQ" and ch in self._mcq_mapping:
            self.answer_var.set(self._mcq_mapping[ch])
        elif q.code == "TF" and ch in ("t", "f"):
            self.answer_var.set("True" if ch == "t" else "False")
        elif ch == "s":
            self.skip_question()
        elif event.keysym == "Return":
            self.next_question()
