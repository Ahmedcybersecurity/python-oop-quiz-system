"""The questions in memory with category/difficulty filtering, search, update, and quiz sampling."""
import random


class QuestionBank:
    def __init__(self):
        self.items = []

    def __len__(self):
        return len(self.items)                                # dunder method

    def add(self, question):
        self.items.append(question)

    def update(self, index, question):
        self.items[index] = question
        return question

    def remove(self, index):
        return self.items.pop(index)

    def find(self, category=None, difficulty=None):           # optional arguments
        result = []
        for q in self.items:
            cat_ok = category in (None, "", "All") or q.category.lower() == str(category).lower()
            diff_ok = difficulty in (None, "", "All") or q.difficulty.lower() == str(difficulty).lower()
            if cat_ok and diff_ok:
                result.append(q)
        return result

    def search(self, category=None, difficulty=None, keyword=""):
        """Generator yielding (index, question) matching category, difficulty, and keyword."""
        kw = str(keyword or "").strip().lower()
        for idx, q in enumerate(self.items):
            cat_ok = category in (None, "", "All") or q.category.lower() == str(category).lower()
            diff_ok = difficulty in (None, "", "All") or q.difficulty.lower() == str(difficulty).lower()
            kw_ok = (
                not kw
                or kw in q.text.lower()
                or kw in q.category.lower()
                or kw in q.code.lower()
                or kw in q.difficulty.lower()
            )
            if cat_ok and diff_ok and kw_ok:
                yield idx, q

    def categories(self):
        return ["All"] + sorted({q.category for q in self.items})

    def difficulties(self):
        return ["All", "Easy", "Medium", "Hard"]

    def get_quiz_set(self, category=None, difficulty=None, shuffle=False, limit=None):
        selected = self.find(category=category, difficulty=difficulty)
        if shuffle:
            random.shuffle(selected)
        if limit and int(limit) > 0:
            selected = selected[:int(limit)]
        return selected

    def stats(self):
        total_marks = sum(q.marks for q in self.items)
        by_type = {}
        for q in self.items:
            by_type[q.code] = by_type.get(q.code, 0) + 1
        return {
            "count": len(self.items),
            "categories": len({q.category for q in self.items}),
            "total_marks": total_marks,
            "by_type": by_type,
        }
