"""Question Bank Manager: add, edit/update, delete, search, filter by category & difficulty, save/load."""
import tkinter as tk
from tkinter import ttk

from Frontend.ui.widgets import FONT_BODY, FONT_SUBTITLE, FONT_TITLE, button, get_theme, recolor_button


class QuestionsScreen(tk.Frame):
    FIELDS = [
        ("Question text", "text"),
        ("Category", "cat"),
        ("Options a|b|c (MCQ only)", "opt"),
        ("Correct (1..N / True-False / word)", "cor"),
        ("Marks", "marks"),
        ("Explanation (optional)", "exp"),
    ]

    def __init__(self, parent, app):
        t = get_theme()
        super().__init__(parent, bg=t["bg"], padx=22, pady=14)
        self.app = app
        self._visible_indices = []
        self._editing_index = None
        self._themed_frames = []
        self._themed_labels = []
        self._buttons = []

        header = tk.Frame(self, bg=t["bg"])
        header.pack(fill="x", pady=(0, 8))
        self._themed_frames.append((header, "bg"))
        title = tk.Label(header, text="Question Bank Manager", font=FONT_TITLE, bg=t["bg"], fg=t["text"])
        title.pack(side="left")
        self._themed_labels.append((title, "bg", "text"))

        self.edit_badge = tk.Label(header, text="Mode: Create New Question", font=FONT_SUBTITLE, bg=t["bg"], fg=t["primary"])
        self.edit_badge.pack(side="right")
        self._themed_labels.append((self.edit_badge, "bg", "primary"))

        # Form Card
        form_card = tk.Frame(self, bg=t["card"], highlightbackground=t["border"], highlightthickness=1, padx=14, pady=10)
        form_card.pack(fill="x", pady=(0, 10))
        self._themed_frames.append((form_card, "card"))

        top_selectors = tk.Frame(form_card, bg=t["card"])
        top_selectors.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
        self._themed_frames.append((top_selectors, "card"))

        l_type = tk.Label(top_selectors, text="Type:", font=FONT_BODY, bg=t["card"], fg=t["text"])
        l_type.pack(side="left")
        self._themed_labels.append((l_type, "card", "text"))
        self.type_var = tk.StringVar(value="MCQ")
        ttk.Combobox(top_selectors, textvariable=self.type_var, values=["MCQ", "TF", "FITB"], state="readonly", width=10).pack(
            side="left", padx=(6, 18)
        )

        l_diff = tk.Label(top_selectors, text="Difficulty:", font=FONT_BODY, bg=t["card"], fg=t["text"])
        l_diff.pack(side="left")
        self._themed_labels.append((l_diff, "card", "text"))
        self.diff_var = tk.StringVar(value="Medium")
        ttk.Combobox(top_selectors, textvariable=self.diff_var, values=["Easy", "Medium", "Hard"], state="readonly", width=12).pack(
            side="left", padx=6
        )

        self.entries = {}
        for row, (label, key) in enumerate(self.FIELDS, start=1):    # for loop + tuple unpacking
            lbl = tk.Label(form_card, text=label, font=FONT_BODY, bg=t["card"], fg=t["text"])
            lbl.grid(row=row, column=0, sticky="w", pady=2)
            self._themed_labels.append((lbl, "card", "text"))
            ent = tk.Entry(form_card, width=64, font=FONT_BODY, bg=t["input_bg"], fg=t["input_fg"], insertbackground=t["text"])
            ent.grid(row=row, column=1, padx=10, pady=2, sticky="w")
            self.entries[key] = ent
        self.entries["marks"].insert(0, "1")

        # Action Buttons
        buttons = tk.Frame(self, bg=t["bg"])
        buttons.pack(fill="x", pady=(0, 8))
        self._themed_frames.append((buttons, "bg"))
        actions = [
            ("Add Question", self.add, "primary"),
            ("Load to Edit", self.load_selected_for_edit, "secondary"),
            ("Update Question", self.update_selected, "success"),
            ("Delete Selected", self.delete_selected, "danger"),
            ("Bonus Pack (+4)", self.load_bonus, "secondary"),
            ("Save CSV", self.save_csv, "secondary"),
            ("Load CSV", self.load_csv, "secondary"),
            ("Save JSON", self.save_json, "secondary"),
            ("Load JSON", self.load_json, "secondary"),
        ]
        for text, action, var in actions:
            b = button(buttons, text, lambda a=action: self.app.safe(a), variant=var, padx=10, pady=5)
            b.pack(side="left", padx=(0, 5))
            self._buttons.append(b)

        # Filter & Search Bar
        filter_bar = tk.Frame(self, bg=t["bg"])
        filter_bar.pack(fill="x", pady=(0, 6))
        self._themed_frames.append((filter_bar, "bg"))

        fc_lbl = tk.Label(filter_bar, text="Category:", font=FONT_BODY, bg=t["bg"], fg=t["text"])
        fc_lbl.pack(side="left")
        self._themed_labels.append((fc_lbl, "bg", "text"))
        self.filter_cat = tk.StringVar(value="All")
        self.cat_combo = ttk.Combobox(filter_bar, textvariable=self.filter_cat, values=["All"], state="readonly", width=15)
        self.cat_combo.pack(side="left", padx=(5, 12))
        self.cat_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh_list())

        fd_lbl = tk.Label(filter_bar, text="Difficulty:", font=FONT_BODY, bg=t["bg"], fg=t["text"])
        fd_lbl.pack(side="left")
        self._themed_labels.append((fd_lbl, "bg", "text"))
        self.filter_diff = tk.StringVar(value="All")
        self.diff_combo = ttk.Combobox(
            filter_bar, textvariable=self.filter_diff, values=["All", "Easy", "Medium", "Hard"], state="readonly", width=12
        )
        self.diff_combo.pack(side="left", padx=(5, 12))
        self.diff_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh_list())

        fs_lbl = tk.Label(filter_bar, text="Search:", font=FONT_BODY, bg=t["bg"], fg=t["text"])
        fs_lbl.pack(side="left")
        self._themed_labels.append((fs_lbl, "bg", "text"))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_list())
        self.search_entry = tk.Entry(
            filter_bar, textvariable=self.search_var, width=28, font=FONT_BODY,
            bg=t["input_bg"], fg=t["input_fg"], insertbackground=t["text"]
        )
        self.search_entry.pack(side="left", padx=6)

        self.listbox = tk.Listbox(
            self, font=FONT_BODY, height=10, selectmode=tk.SINGLE,
            bg=t["card"], fg=t["text"], selectbackground=t["primary"], selectforeground="white"
        )
        self.listbox.pack(fill="both", expand=True)

    def apply_theme(self):
        t = get_theme()
        self.configure(bg=t["bg"])
        for frm, key in self._themed_frames:
            frm.configure(bg=t[key])
            if key == "card":
                frm.configure(highlightbackground=t["border"])
        for lbl, bg_k, fg_k in self._themed_labels:
            lbl.configure(bg=t[bg_k], fg=t[fg_k])
        for ent in self.entries.values():
            ent.configure(bg=t["input_bg"], fg=t["input_fg"], insertbackground=t["text"])
        self.search_entry.configure(bg=t["input_bg"], fg=t["input_fg"], insertbackground=t["text"])
        self.listbox.configure(bg=t["card"], fg=t["text"], selectbackground=t["primary"], selectforeground="white")
        for b in self._buttons:
            recolor_button(b)

    def on_show(self, **_kwargs):
        self.refresh_list()

    def refresh_list(self):
        self.cat_combo["values"] = self.app.quiz.bank.categories()
        if self.filter_cat.get() not in self.cat_combo["values"]:
            self.filter_cat.set("All")
        self.listbox.delete(0, tk.END)
        self._visible_indices.clear()
        for idx, q in self.app.quiz.bank.search(
            category=self.filter_cat.get(),
            difficulty=self.filter_diff.get(),
            keyword=self.search_var.get(),
        ):
            self._visible_indices.append(idx)
            self.listbox.insert(tk.END, f"Q{idx + 1}. [{q.code}] {q.report_line()}")

    def _clear_form(self):
        for key in ("text", "opt", "cor", "exp"):
            self.entries[key].delete(0, tk.END)
        self.entries["marks"].delete(0, tk.END)
        self.entries["marks"].insert(0, "1")
        self._editing_index = None
        self.edit_badge.config(text="Mode: Create New Question")

    def _collect_form(self):
        form = {key: w.get().strip() for key, w in self.entries.items()}   # dict comprehension
        form["type"] = self.type_var.get()
        form["diff"] = self.diff_var.get()
        return form

    def add(self):
        q = self.app.quiz.add_question(self._collect_form())
        self._clear_form()
        self.refresh_list()
        self.app.notify(f"Added [{q.code} | {q.difficulty}] question: {q.text}")

    def load_selected_for_edit(self):
        sel = self.listbox.curselection()
        if not sel:
            self.app.notify("Select a question from the list to edit.")
            return
        bank_idx = self._visible_indices[sel[0]]
        q = self.app.quiz.bank.items[bank_idx]
        self._editing_index = bank_idx
        self.type_var.set(q.code)
        self.diff_var.set(q.difficulty)
        self._clear_form_values_only()
        self.entries["text"].insert(0, q.text)
        self.entries["cat"].insert(0, q.category)
        if q.code == "MCQ":
            self.entries["opt"].insert(0, "|".join(q.options))
        self.entries["cor"].insert(0, str(q.correct))
        self.entries["marks"].insert(0, str(q.marks))
        self.entries["exp"].insert(0, q.explanation)
        self.edit_badge.config(text=f"Mode: Editing Q{bank_idx + 1}")
        self.app.notify(f"Loaded Q{bank_idx + 1} into form. Modify fields and click 'Update Question'.")

    def _clear_form_values_only(self):
        for w in self.entries.values():
            w.delete(0, tk.END)

    def update_selected(self):
        if self._editing_index is None:
            self.app.notify("Click 'Load to Edit' on a selected question first.")
            return
        q = self.app.quiz.update_question(self._editing_index, self._collect_form())
        self._clear_form()
        self.refresh_list()
        self.app.notify(f"Updated question: {q.text}")

    def delete_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            self.app.notify("Select a question from the list first.")
            return
        removed = self.app.quiz.delete_question(self._visible_indices[sel[0]])
        self._clear_form()
        self.refresh_list()
        self.app.notify(f"Deleted: {removed.text}")

    def load_bonus(self):
        msg = self.app.quiz.load_bonus_pack()
        self.refresh_list()
        self.app.notify(msg)

    def save_csv(self):
        self.app.notify(self.app.quiz.save_csv())

    def load_csv(self):
        msg = self.app.quiz.load_csv()
        self._clear_form()
        self.refresh_list()
        self.app.notify(msg)

    def save_json(self):
        self.app.notify(self.app.quiz.save_json())

    def load_json(self):
        msg = self.app.quiz.load_json()
        self._clear_form()
        self.refresh_list()
        self.app.notify(msg)
