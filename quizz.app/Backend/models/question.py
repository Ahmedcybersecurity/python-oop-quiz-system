"""Question classes: ABC, MCQ, True/False, Fill-in-the-Blank, difficulty levels, and factory."""
from abc import ABC, abstractmethod

from Backend.models.errors import InvalidInput

TRUE_WORDS, FALSE_WORDS = {"true", "t", "yes", "y"}, {"false", "f", "no", "n"}   # sets
DIFFICULTIES = ("Easy", "Medium", "Hard")


def to_int(raw, name):                                      # data type conversion + exception
    try:
        return int(str(raw).strip())
    except ValueError:
        raise InvalidInput(f"{name} must be a whole number, you typed '{raw}'") from None


def normalize_difficulty(raw):
    val = str(raw or "Medium").strip().capitalize()
    if val not in DIFFICULTIES:
        raise InvalidInput(f"Difficulty must be one of {', '.join(DIFFICULTIES)}")
    return val


class ReportMixin:                                          # mixin class
    def report_line(self):
        return f"{self} [{self.difficulty}] | {self.marks} mark(s)"


class Question(ABC):                                        # abstract base class
    def __init__(self, text, correct, category="General", marks=1, difficulty="Medium", explanation=""):
        if not str(text).strip():
            raise InvalidInput("Question text cannot be empty")
        self._text = str(text).strip()                      # protected attribute
        self.category = str(category).strip() or "General"  # public attribute
        self.difficulty = normalize_difficulty(difficulty)
        self.__correct = correct                            # private attribute
        self.marks = marks                                  # validated property
        self.explanation = str(explanation or "").strip()

    text = property(lambda s: s._text)                      # read-only property
    correct = property(lambda s: s.__correct)               # read-only property

    @property
    def marks(self):
        return self.__marks

    @marks.setter
    def marks(self, value):                                 # validation
        value = to_int(value, "Marks")
        if value <= 0:
            raise InvalidInput("Marks must be greater than 0")
        self.__marks = value

    def __str__(self):
        return f"[{self.category}] {self._text}"            # __str__

    def check(self, raw):
        return self.parse(raw) == self.__correct

    @abstractmethod
    def parse(self, raw): ...

    @abstractmethod
    def row(self): ...


class MCQQuestion(Question, ReportMixin):                   # multiple inheritance
    code = "MCQ"                                            # class attribute

    def __init__(self, text, options, correct, category="General", marks=1, difficulty="Medium", explanation=""):
        options, correct = tuple(o.strip() for o in options), to_int(correct, "Correct option")   # tuple
        if len(options) < 2 or "" in options or not 1 <= correct <= len(options):
            raise InvalidInput("Need 2+ options and a correct number in range")
        super().__init__(text, correct, category, marks, difficulty, explanation)   # super()
        self._options = options

    @property
    def options(self):
        return self._options

    def __str__(self):                                      # overriding __str__
        return super().__str__() + "\n     " + "  ".join(f"{i}) {o}" for i, o in enumerate(self._options, 1))

    def parse(self, raw):                                   # overriding
        choice = to_int(raw, "Answer")
        if not 1 <= choice <= len(self._options):
            raise InvalidInput(f"Answer must be 1 to {len(self._options)}")
        return choice

    def row(self):
        return [self.code, self.text, self.category, self.marks, "|".join(self._options),
                self.correct, self.difficulty, self.explanation]


class TrueFalseQuestion(Question, ReportMixin):
    code = "TF"

    def __init__(self, text, correct, category="General", marks=1, difficulty="Medium", explanation=""):
        super().__init__(text, self.to_bool(correct), category, marks, difficulty, explanation)

    @staticmethod
    def to_bool(raw):                                       # static method + set membership
        word = str(raw).strip().lower()
        if word in TRUE_WORDS | FALSE_WORDS:
            return word in TRUE_WORDS
        raise InvalidInput(f"'{raw}' is not True or False")

    def __str__(self):
        return super().__str__() + "\n     True or False"   # overriding __str__

    def parse(self, raw):
        return self.to_bool(raw)                            # overriding

    def row(self):
        return [self.code, self.text, self.category, self.marks, "",
                self.correct, self.difficulty, self.explanation]


class FillBlankQuestion(Question, ReportMixin):             # Fill-in-the-Blank subclass
    code = "FITB"

    def __init__(self, text, correct, category="General", marks=1, difficulty="Medium", explanation=""):
        cleaned = str(correct).strip()
        if not cleaned:
            raise InvalidInput("Correct answer cannot be empty")
        super().__init__(text, cleaned, category, marks, difficulty, explanation)

    def __str__(self):
        return super().__str__() + "\n     Fill in the blank"

    def parse(self, raw):
        val = str(raw).strip()
        if not val:
            raise InvalidInput("Answer cannot be empty")
        return val

    def check(self, raw):
        return self.parse(raw).lower() == str(self.correct).strip().lower()

    def row(self):
        return [self.code, self.text, self.category, self.marks, "",
                self.correct, self.difficulty, self.explanation]


def build_question(row):                                    # factory function
    qtype = str(row.get("type", "MCQ")).strip().upper()
    diff = row.get("difficulty") or "Medium"
    exp = row.get("explanation", "")
    if qtype == "MCQ":
        return MCQQuestion(row["text"], row["options"].split("|"), row["correct"],
                           row["category"], row["marks"], diff, exp)
    if qtype == "FITB":
        return FillBlankQuestion(row["text"], row["correct"], row["category"], row["marks"], diff, exp)
    return TrueFalseQuestion(row["text"], row["correct"], row["category"], row["marks"], diff, exp)
