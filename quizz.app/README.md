# Quizz — Question Bank & Attempting Scoring

A Python OOP desktop application for building multi-format question banks and evaluating quiz attempts with smart scoring, live themes, analytics, and persistent storage.

## Run It
1. Install Python 3.10 or newer (with Tkinter).
2. Open the `quizz.app` folder and run:
   ```bash
   python Frontend/main.py
   ```
3. Type `gui` to launch the window, or `exit` to quit.

## Key Features
- **3-Theme Modern Interface:** Switch seamlessly between **Royal Indigo**, **Midnight Slate (Dark Mode)**, and **Emerald Sage** from the top bar.
- **Question Bank Manager:**
  - Supports **MCQ**, **True/False (`TF`)**, and **Fill-in-the-Blank (`FITB`)** questions.
  - Assign **Difficulty Levels** (`Easy`, `Medium`, `Hard`), marks, and explanations.
  - **Add**, **Load to Edit & Update**, **Delete**, search by keyword, filter by category/difficulty, or load a **Bonus Sample Pack**.
  - Full **CSV** and **JSON** import/export.
- **Attempt Quiz & Scoring Engine:**
  - **Exam Mode:** `+marks` for correct, `-0.25 × marks` for wrong, `0` for skipped (floor at `0`).
  - **Practice Mode:** `0` negative penalty + instant inline answer & explanation checking.
  - Filter by category & difficulty, limit question count, shuffle questions & MCQ options, use keyboard shortcuts (`1–4`, `T/F`, `Enter`, `S`), and track time with a color-coded **30s countdown progress bar**.
- **Scoring Analytics, Report Export & Persistent Leaderboard:**
  - Topic-by-topic accuracy breakdown, question-by-question review, `.txt` score report export, and persistent leaderboard saved in `Assets/leaderboard.json`.

## OOP Concepts Used
Abstract Base Class (`ABC`), inheritance, `super()`, multiple inheritance with `ReportMixin`, MRO, polymorphism, method overriding, encapsulation (private/protected attributes & validated properties), static/class/instance methods, operator overloading (`__lt__`), dunder methods (`__len__`, `__str__`), custom decorators (`@logged`), global variables, factory function (`build_question`), recursion (`ranked`), generators (`search`), and CSV/JSON file handling.
