"""Dashboard for Quizz: Question Bank & Attempting Scoring."""
import tkinter as tk

from Frontend.ui.widgets import FONT_BODY, FONT_HERO, FONT_SMALL, FONT_SUBTITLE, button, get_theme, recolor_button


class HomeScreen(tk.Frame):
    def __init__(self, parent, app):
        t = get_theme()
        super().__init__(parent, bg=t["bg"], padx=28, pady=18)
        self.app = app
        self._themed_labels = []
        self._themed_frames = []
        self._kpi_cards = []
        self._buttons = []

        # Hero Banner
        self.hero = tk.Frame(self, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=22, pady=18)
        self.hero.pack(fill="x", pady=(0, 14))
        self._themed_frames.append((self.hero, "card"))

        hero_left = tk.Frame(self.hero, bg=t["card"])
        hero_left.pack(side="left", fill="x", expand=True)
        self._themed_frames.append((hero_left, "card"))

        lbl1 = tk.Label(hero_left, text="Quizz — Question Bank & Attempting Scoring", font=FONT_HERO, bg=t["card"], fg=t["text"])
        lbl1.pack(anchor="w")
        self._themed_labels.append((lbl1, "card", "text"))

        lbl2 = tk.Label(
            hero_left,
            text="Build multi-format question banks (MCQ, True/False, Fill-in-the-Blank) and evaluate attempts with smart scoring.",
            font=FONT_BODY,
            bg=t["card"],
            fg=t["muted"],
        )
        lbl2.pack(anchor="w", pady=(4, 0))
        self._themed_labels.append((lbl2, "card", "muted"))

        cta_box = tk.Frame(self.hero, bg=t["card"])
        cta_box.pack(side="right")
        self._themed_frames.append((cta_box, "card"))
        b1 = button(cta_box, "Open Question Bank", lambda: app.show("questions"), variant="secondary")
        b1.pack(side="left", padx=6)
        b2 = button(cta_box, "Start Quiz Attempt", lambda: app.show("quiz"), variant="primary")
        b2.pack(side="left", padx=6)
        self._buttons.extend([b1, b2])

        # 4 KPI Stat Cards
        kpi_row = tk.Frame(self, bg=t["bg"])
        kpi_row.pack(fill="x", pady=(0, 14))
        self._themed_frames.append((kpi_row, "bg"))
        for col in range(4):
            kpi_row.grid_columnconfigure(col, weight=1)

        self.kpi_vars = {
            "questions": tk.StringVar(value="0"),
            "categories": tk.StringVar(value="0"),
            "attempts": tk.StringVar(value="0"),
            "avg": tk.StringVar(value="0.0%"),
        }
        specs = [
            ("Question Bank", self.kpi_vars["questions"], "Total active questions"),
            ("Topics / Categories", self.kpi_vars["categories"], "Unique subject areas"),
            ("Quiz Attempts", self.kpi_vars["attempts"], "Recorded student runs"),
            ("Average Score", self.kpi_vars["avg"], "Across all scored attempts"),
        ]
        for col, (title, var, sub) in enumerate(specs):
            card = tk.Frame(kpi_row, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=14, pady=12)
            card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 6, 0 if col == 3 else 6))
            self._kpi_cards.append(card)
            t_lbl = tk.Label(card, text=title, font=FONT_SMALL, bg=t["card"], fg=t["muted"])
            t_lbl.pack(anchor="w")
            v_lbl = tk.Label(card, textvariable=var, font=("Segoe UI", 18, "bold"), bg=t["card"], fg=t["primary"])
            v_lbl.pack(anchor="w", pady=(2, 2))
            s_lbl = tk.Label(card, text=sub, font=FONT_SMALL, bg=t["card"], fg=t["muted"])
            s_lbl.pack(anchor="w")
            self._themed_labels.extend([(t_lbl, "card", "muted"), (v_lbl, "card", "primary"), (s_lbl, "card", "muted")])

        # Bottom Split: Scoring Rules Card + Live Leaderboard
        bottom = tk.Frame(self, bg=t["bg"])
        bottom.pack(fill="both", expand=True)
        bottom.grid_columnconfigure(0, weight=2)
        bottom.grid_columnconfigure(1, weight=3)
        bottom.grid_rowconfigure(0, weight=1)
        self._themed_frames.append((bottom, "bg"))

        rules_card = tk.Frame(bottom, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=16, pady=14)
        rules_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._themed_frames.append((rules_card, "card"))

        r_head = tk.Label(rules_card, text="Scoring & Grading Policy", font=FONT_SUBTITLE, bg=t["card"], fg=t["text"])
        r_head.pack(anchor="w", pady=(0, 8))
        self._themed_labels.append((r_head, "card", "text"))

        rules_lines = [
            "• Exam Mode: +marks for correct, -0.25×marks for wrong.",
            "• Practice Mode: 0 penalty + instant explanations.",
            "• Blank / Skipped answers award 0 marks.",
            "• Minimum floor score is 0 (never negative).",
            "• Grades: A (80%+), B (65%+), C (50%+), F (<50%).",
            "• Passing Threshold: 50% or higher.",
        ]
        for line in rules_lines:
            rl = tk.Label(rules_card, text=line, font=FONT_BODY, bg=t["card"], fg=t["muted"], anchor="w", justify="left")
            rl.pack(fill="x", pady=3)
            self._themed_labels.append((rl, "card", "muted"))

        b3 = button(rules_card, "View Detailed Reports", lambda: app.show("review"), variant="secondary")
        b3.pack(anchor="w", pady=(14, 0))
        self._buttons.append(b3)

        lb_card = tk.Frame(bottom, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=16, pady=14)
        lb_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._themed_frames.append((lb_card, "card"))

        lb_head = tk.Label(lb_card, text="Top Leaderboard Standings", font=FONT_SUBTITLE, bg=t["card"], fg=t["text"])
        lb_head.pack(anchor="w", pady=(0, 6))
        self._themed_labels.append((lb_head, "card", "text"))

        self.board_text = tk.Text(lb_card, wrap="word", font=FONT_BODY, bd=0, bg=t["card"], fg=t["text"])
        self.board_text.pack(fill="both", expand=True)

    def apply_theme(self):
        t = get_theme()
        self.configure(bg=t["bg"])
        for frm, key in self._themed_frames:
            frm.configure(bg=t[key])
            if key == "card":
                frm.configure(highlightbackground=t["border"])
        for card in self._kpi_cards:
            card.configure(bg=t["card"], highlightbackground=t["border"])
        for lbl, bg_k, fg_k in self._themed_labels:
            lbl.configure(bg=t[bg_k], fg=t[fg_k])
        for b in self._buttons:
            recolor_button(b)
        self.board_text.configure(bg=t["card"], fg=t["text"])

    def on_show(self, **_kwargs):
        stats = self.app.quiz.analytics()
        self.kpi_vars["questions"].set(f"{stats['count']} ({stats['total_marks']}m)")
        self.kpi_vars["categories"].set(str(stats["categories"]))
        self.kpi_vars["attempts"].set(str(stats["attempts"]))
        self.kpi_vars["avg"].set(f"{stats['avg_score']}% (Pass {stats['pass_rate']}%)")

        self.board_text.config(state="normal")
        self.board_text.delete("1.0", tk.END)
        self.board_text.insert(tk.END, self.app.quiz.leaderboard())
        self.board_text.config(state="disabled")
