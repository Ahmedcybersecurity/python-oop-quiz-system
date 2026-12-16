"""Service layer for Quizz: Question Bank & Attempting Scoring."""
from Backend.models.errors import InvalidInput
from Backend.models.question import FillBlankQuestion, MCQQuestion, TrueFalseQuestion, build_question
from Backend.models.question_bank import QuestionBank
from Backend.models.result import Result, ranked
from Backend.services.decorators import logged
from Backend.storage import file_store


class QuizService:
    def __init__(self):
        self.bank = QuestionBank()
        self.results = [Result.from_dict(d) for d in file_store.read_leaderboard()]

    def start(self):
        """Load the saved CSV if there is one, otherwise the sample questions."""
        try:
            return self.load_csv()
        except FileNotFoundError:
            self.bank.items = [build_question(dict(zip(file_store.HEADER, r))) for r in file_store.SAMPLE_ROWS]
            return "No saved file yet. Loaded sample data"

    def _build_from_form(self, form):
        qtype = str(form.get("type", "")).strip().upper()
        diff = form.get("diff") or form.get("difficulty") or "Medium"
        exp = form.get("exp", "")
        if not qtype:
            qtype = "MCQ" if form.get("opt", "").strip() else "TF"
        if qtype == "MCQ":
            return MCQQuestion(form["text"], form["opt"].split("|"), form["cor"], form["cat"], form["marks"], diff, exp)
        if qtype == "FITB":
            return FillBlankQuestion(form["text"], form["cor"], form["cat"], form["marks"], diff, exp)
        return TrueFalseQuestion(form["text"], form["cor"], form["cat"], form["marks"], diff, exp)

    @logged
    def add_question(self, form):                           # form = dict of text typed in the screen
        q = self._build_from_form(form)
        self.bank.add(q)
        return q

    @logged
    def update_question(self, index, form):
        if not 0 <= index < len(self.bank):
            raise InvalidInput("Please select a valid question to update")
        q = self._build_from_form(form)
        return self.bank.update(index, q)

    @logged
    def delete_question(self, index):
        if not 0 <= index < len(self.bank):
            raise InvalidInput("Please select a valid question to delete")
        return self.bank.remove(index)

    @logged
    def load_bonus_pack(self):
        existing = {q.text.lower() for q in self.bank.items}
        added = 0
        for row in file_store.BONUS_SAMPLE_ROWS:
            q = build_question(dict(zip(file_store.HEADER, row)))
            if q.text.lower() not in existing:
                self.bank.add(q)
                existing.add(q.text.lower())
                added += 1
        return f"Added {added} bonus questions (FITB, Easy & Hard)!"

    def listing(self, category=None, difficulty=None, keyword=""):
        matches = list(self.bank.search(category=category, difficulty=difficulty, keyword=keyword))
        return "\n".join(f"Q{idx + 1}. {q.report_line()}" for idx, q in matches) or "No questions yet."

    @logged
    def take_quiz(self, name, answers_text, questions=None, duration_sec=0.0, mode="Exam"):
        if isinstance(answers_text, (list, tuple)):
            answers = [str(a).strip() for a in answers_text]
        else:
            answers = [a.strip() for a in str(answers_text).split(",")]
        active_questions = questions if questions is not None else self.bank.find()
        result = Result.from_answers(name, active_questions, answers, duration_sec=duration_sec, mode=mode)
        self.results.append(result)
        self._persist_leaderboard()
        return result

    def _persist_leaderboard(self):
        try:
            file_store.write_leaderboard([r.to_dict() for r in self.results])
        except OSError:
            pass

    @logged
    def clear_leaderboard(self):
        self.results.clear()
        self._persist_leaderboard()
        return "Leaderboard cleared."

    def leaderboard(self):
        if not self.results:
            return "No results yet."
        scores = list(map(lambda r: r.percent, self.results))   # map + lambda
        avg = round(sum(scores) / len(scores), 1)
        return "\n".join(ranked(sorted(self.results, reverse=True))) + f"\n\nAverage: {avg}%"

    def analytics(self):
        bank_stats = self.bank.stats()
        attempts = len(self.results)
        avg = round(sum(r.percent for r in self.results) / attempts, 1) if attempts else 0.0
        passes = sum(1 for r in self.results if r.passed)
        pass_rate = round((passes / attempts) * 100, 1) if attempts else 0.0
        return {
            **bank_stats,
            "attempts": attempts,
            "avg_score": avg,
            "pass_rate": pass_rate,
        }

    def export_result(self, result, path):
        saved = file_store.export_text_report(result.to_report_text(), path)
        return f"Exported score report to {saved.name}"

    @logged
    def save_csv(self):
        file_store.write_csv([q.row() for q in self.bank.items])
        return f"Saved {len(self.bank)} questions to {file_store.CSV_FILE.name}"

    @logged
    def load_csv(self):
        self.bank.items = [build_question(r) for r in file_store.read_csv()]
        return f"Loaded {len(self.bank)} questions from {file_store.CSV_FILE.name}"

    @logged
    def save_json(self):
        file_store.write_json([q.row() for q in self.bank.items])
        return f"Saved {len(self.bank)} questions to {file_store.JSON_FILE.name} (JSON)"

    @logged
    def load_json(self):
        self.bank.items = [build_question(r) for r in file_store.read_json()]
        return f"Loaded {len(self.bank)} questions from {file_store.JSON_FILE.name} (JSON)"
