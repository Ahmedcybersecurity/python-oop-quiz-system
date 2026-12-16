"""Graded attempt: Exam (-0.25) or Practice (0 penalty) scoring, category analytics, and ranking."""
from datetime import datetime
from Backend.models.errors import InvalidInput

PASS_MARK, NEG = 50, 0.25                                   # wrong answer = -0.25 x marks in Exam mode
GRADES = (("A", 80), ("B", 65), ("C", 50))                  # tuple of (grade, minimum %)


def _display_answer(question, raw):
    if getattr(question, "code", "") == "MCQ":
        try:
            idx = int(str(raw).strip())
            if 1 <= idx <= len(question.options):
                return f"{idx}) {question.options[idx - 1]}"
        except ValueError:
            pass
    return str(raw)


class Result:
    def __init__(self, name, score, total, breakdown=None, duration_sec=0.0,
                 timestamp=None, mode="Exam", category_stats=None):
        self.name, self.score, self.total = name, round(float(score), 2), total
        self.breakdown = breakdown or []
        self.duration_sec = round(float(duration_sec), 1)
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.mode = mode or "Exam"
        self.category_stats = category_stats or {}

    @property
    def percent(self):
        return round(self.score / self.total * 100, 1) if self.total else 0.0

    @property
    def grade(self):
        return next((g for g, low in GRADES if self.percent >= low), "F")  # generator + next()

    @property
    def passed(self):
        return self.percent >= PASS_MARK

    @classmethod
    def from_answers(cls, name, questions, answers, duration_sec=0.0, mode="Exam"):    # classmethod
        if not name.strip() or not questions or len(answers) != len(questions):
            raise InvalidInput(f"Need a name, questions and {len(questions)} comma-separated answers")
        penalty = NEG if str(mode).lower() == "exam" else 0.0
        score = 0.0
        breakdown = []
        cat_earned = {}
        cat_possible = {}

        for q, raw in zip(questions, answers):              # zip
            raw_str = "" if raw is None else str(raw).strip()
            cat_possible[q.category] = cat_possible.get(q.category, 0.0) + q.marks
            if raw_str:
                if q.check(raw_str):
                    delta = float(q.marks)
                    status = "Correct"
                else:
                    delta = -penalty * q.marks
                    status = "Wrong"
                score += delta
                cat_earned[q.category] = cat_earned.get(q.category, 0.0) + max(delta, 0.0)
                user_disp = _display_answer(q, raw_str)
            else:
                delta = 0.0
                status = "Skipped"
                user_disp = "(Skipped)"
            breakdown.append({
                "question": q.text,
                "category": q.category,
                "difficulty": getattr(q, "difficulty", "Medium"),
                "status": status,
                "user_answer": user_disp,
                "correct_answer": _display_answer(q, q.correct),
                "delta": round(delta, 2),
                "explanation": getattr(q, "explanation", ""),
            })

        category_stats = {
            cat: round((cat_earned.get(cat, 0.0) / tot) * 100, 1) if tot else 0.0
            for cat, tot in cat_possible.items()
        }
        return cls(
            name.strip(),
            max(score, 0),
            sum(q.marks for q in questions),
            breakdown=breakdown,
            duration_sec=duration_sec,
            mode=mode,
            category_stats=category_stats,
        )

    def to_dict(self):
        return {
            "name": self.name,
            "score": self.score,
            "total": self.total,
            "duration_sec": self.duration_sec,
            "timestamp": self.timestamp,
            "mode": self.mode,
            "category_stats": self.category_stats,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data.get("name", "Student"),
            score=data.get("score", 0.0),
            total=data.get("total", 1),
            duration_sec=data.get("duration_sec", 0.0),
            timestamp=data.get("timestamp"),
            mode=data.get("mode", "Exam"),
            category_stats=data.get("category_stats", {}),
        )

    def to_report_text(self):
        lines = [
            "============================================================",
            "  QUIZZ — QUESTION BANK & ATTEMPTING SCORING REPORT",
            "============================================================",
            f"Student   : {self.name}",
            f"Date/Time : {self.timestamp}",
            f"Mode      : {self.mode}",
            f"Score     : {self.score} / {self.total} ({self.percent}%)",
            f"Grade     : {self.grade} ({'PASS' if self.passed else 'FAIL'})",
            f"Duration  : {self.duration_sec}s",
            "",
        ]
        if self.category_stats:
            lines.append("Category Accuracy:")
            for cat, pct in self.category_stats.items():
                lines.append(f"  - {cat}: {pct}%")
            lines.append("")
        lines.append("Question-by-Question Breakdown:")
        for idx, item in enumerate(self.breakdown, start=1):
            sign = "+" if item["delta"] > 0 else ""
            lines.append(f"Q{idx}. [{item['status']}] ({sign}{item['delta']} marks) {item['question']}")
            lines.append(f"    Your Answer   : {item['user_answer']}")
            lines.append(f"    Correct Answer: {item['correct_answer']}")
            if item.get("explanation"):
                lines.append(f"    Explanation   : {item['explanation']}")
            lines.append("")
        return "\n".join(lines)

    def __str__(self):
        return (
            f"{self.name}: {self.score}/{self.total} ({self.percent}%) "
            f"Grade {self.grade} {'PASS' if self.passed else 'FAIL'} [{self.mode}]"
        )

    def __lt__(self, other):
        return self.percent < other.percent                 # operator overloading


def ranked(results, rank=1):                                # recursion
    return [] if not results else [f"{rank}. {results[0]}"] + ranked(results[1:], rank + 1)
