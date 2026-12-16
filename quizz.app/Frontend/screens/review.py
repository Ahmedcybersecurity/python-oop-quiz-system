"""Post-quiz scoring analytics, category accuracy, report export, and persistent leaderboard."""
import tkinter as tk
from tkinter import filedialog

from Frontend.ui.widgets import FONT_BODY, FONT_SUBTITLE, FONT_TITLE, button, get_theme, recolor_button


class ReviewScreen(tk.Frame):
    def __init__(self, parent, app):
        t = get_theme()
        super().__init__(parent, bg=t["bg"], padx=22, pady=14)
        self.app = app
        self._last_result = None
        self._themed_frames = []
        self._themed_labels = []
        self._buttons = []

        top = tk.Frame(self, bg=t["bg"])
        top.pack(fill="x", pady=(0, 8))
        self._themed_frames.append((top, "bg"))
        lbl = tk.Label(top, text="Scoring Analytics & Leaderboard", font=FONT_TITLE, bg=t["bg"], fg=t["text"])
        lbl.pack(side="left")
        self._themed_labels.append((lbl, "bg", "text"))

        b_clear = button(top, "Clear Leaderboard", lambda: self.app.safe(self.clear_board), variant="danger", padx=10, pady=5)
        b_clear.pack(side="right", padx=(6, 0))
        b_export = button(top, "Export Score Report (.txt)", lambda: self.app.safe(self.export_report), variant="success", padx=10, pady=5)
        b_export.pack(side="right")
        self._buttons.extend([b_clear, b_export])

        self.banner = tk.Label(
            self,
            text="Complete a quiz attempt to view detailed scoring analytics & answer breakdown.",
            font=FONT_SUBTITLE,
            bg=t["card_alt"],
            fg=t["text"],
            padx=16,
            pady=12,
            anchor="w",
        )
        self.banner.pack(fill="x", pady=(0, 10))

        panes = tk.Frame(self, bg=t["bg"])
        panes.pack(fill="both", expand=True)
        panes.grid_columnconfigure(0, weight=3)
        panes.grid_columnconfigure(1, weight=2)
        panes.grid_rowconfigure(0, weight=1)
        self._themed_frames.append((panes, "bg"))

        left = tk.Frame(panes, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=12, pady=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._themed_frames.append((left, "card"))
        l_head = tk.Label(left, text="Attempt Answer & Scoring Breakdown", font=FONT_SUBTITLE, bg=t["card"], fg=t["text"])
        l_head.pack(anchor="w", pady=(0, 6))
        self._themed_labels.append((l_head, "card", "text"))

        self.review_text = tk.Text(left, wrap="word", font=FONT_BODY, bd=0, bg=t["card"], fg=t["text"])
        self.review_text.pack(fill="both", expand=True)

        right = tk.Frame(panes, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=12, pady=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._themed_frames.append((right, "card"))
        r_head = tk.Label(right, text="Persistent Leaderboard", font=FONT_SUBTITLE, bg=t["card"], fg=t["text"])
        r_head.pack(anchor="w", pady=(0, 6))
        self._themed_labels.append((r_head, "card", "text"))

        self.board_text = tk.Text(right, wrap="word", font=FONT_BODY, bd=0, bg=t["card"], fg=t["text"])
        self.board_text.pack(fill="both", expand=True)

    def apply_theme(self):
        t = get_theme()
        self.configure(bg=t["bg"])
        for frm, key in self._themed_frames:
            frm.configure(bg=t[key])
            if key == "card":
                frm.configure(highlightbackground=t["border"])
        for lbl, bg_k, fg_k in self._themed_labels:
            lbl.configure(bg=t[bg_k], fg=t[fg_k])
        self.review_text.configure(bg=t["card"], fg=t["text"])
        self.board_text.configure(bg=t["card"], fg=t["text"])
        if self._last_result is None:
            self.banner.configure(bg=t["card_alt"], fg=t["text"])
        for b in self._buttons:
            recolor_button(b)

    def on_show(self, result=None):
        self.board_text.config(state="normal")
        self.board_text.delete("1.0", tk.END)
        self.board_text.insert(tk.END, self.app.quiz.leaderboard())
        self.board_text.config(state="disabled")

        if result is None:
            return
        self._last_result = result

        status = "PASS" if result.passed else "FAIL"
        bg = "#DCFCE7" if result.passed else "#FEE2E2"
        fg = "#166534" if result.passed else "#991B1B"
        self.banner.config(
            text=(
                f"{result.name}  •  {status} (Grade {result.grade})  •  "
                f"Score: {result.score}/{result.total} ({result.percent}%)  •  "
                f"Mode: {result.mode}  •  Time: {result.duration_sec}s"
            ),
            bg=bg,
            fg=fg,
        )

        self.review_text.config(state="normal")
        self.review_text.delete("1.0", tk.END)
        if result.category_stats:
            cat_line = "  |  ".join(f"{c}: {p}%" for c, p in result.category_stats.items())
            self.review_text.insert(tk.END, f"Topic Accuracy -> {cat_line}\n" + "-" * 58 + "\n\n")

        for idx, item in enumerate(result.breakdown, start=1):
            sign = "+" if item["delta"] > 0 else ""
            self.review_text.insert(
                tk.END,
                f"Q{idx}. [{item['status']}] ({sign}{item['delta']} marks) [{item.get('difficulty', 'Medium')}] {item['question']}\n"
                f"    Your Answer:    {item['user_answer']}\n"
                f"    Correct Answer: {item['correct_answer']}\n"
            )
            if item.get("explanation"):
                self.review_text.insert(tk.END, f"    Explanation:    {item['explanation']}\n")
            self.review_text.insert(tk.END, "\n")
        self.review_text.config(state="disabled")

    def export_report(self):
        if self._last_result is None:
            self.app.notify("Complete a quiz attempt first to export its score report.")
            return
        safe_name = "".join(c if c.isalnum() else "_" for c in self._last_result.name).strip("_") or "student"
        path = filedialog.asksaveasfilename(
            title="Save Score Report",
            defaultextension=".txt",
            initialfile=f"quizz_report_{safe_name}.txt",
            filetypes=[("Text Report", "*.txt")],
        )
        if path:
            msg = self.app.quiz.export_result(self._last_result, path)
            self.app.notify(msg)

    def clear_board(self):
        msg = self.app.quiz.clear_leaderboard()
        self.app.notify(msg)
        self.on_show()
