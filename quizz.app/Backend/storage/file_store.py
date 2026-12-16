"""Reads and writes question bank, leaderboard, and exported scoring reports in Assets."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]                  # the quizz.app folder
ASSETS = ROOT / "Assets"
CSV_FILE = ASSETS / "quiz_data.csv"
JSON_FILE = ASSETS / "quiz_data.json"
LEADERBOARD_FILE = ASSETS / "leaderboard.json"
HEADER = ["type", "text", "category", "marks", "options", "correct", "difficulty", "explanation"]

SAMPLE_ROWS = [
    ["MCQ", "What does __init__ do?", "Classes", 1, "Deletes|Initializes|Copies|Closes", 2, "Easy",
     "__init__ initializes a newly created object instance."],
    ["MCQ", "Which module provides abc?", "Abstraction", 1, "math|abc|os|random", 2, "Easy",
     "Python's built-in abc module provides ABC and @abstractmethod."],
    ["TF", "Python supports multiple inheritance", "Inheritance", 1, "", True, "Medium",
     "A Python class can inherit from multiple parent classes, resolved via MRO."],
    ["TF", "Python overloads methods by name", "Polymorphism", 1, "", False, "Medium",
     "Defining a method with the same name overwrites the previous definition in Python."],
]

BONUS_SAMPLE_ROWS = [
    ["FITB", "Which dunder method defines less-than (<) operator overloading?", "Polymorphism", 2, "", "__lt__", "Medium",
     "__lt__(self, other) implements the < comparison operator."],
    ["MCQ", "Which algorithm resolves diamond inheritance order in Python?", "Inheritance", 2,
     "BFS|C3 Linearization|DFS|Round Robin", 2, "Hard",
     "Python uses C3 Linearization to compute Method Resolution Order (MRO)."],
    ["FITB", "Which keyword calls a parent class method inside a subclass?", "Inheritance", 1, "", "super", "Easy",
     "super() delegates method calls to the next class in the MRO."],
    ["TF", "An abstract class with @abstractmethod can be instantiated directly", "Abstraction", 2, "", False, "Hard",
     "Subclasses must implement all abstract methods before instantiation."],
]


def write_csv(rows, path=CSV_FILE):
    normalized = [r if len(r) >= len(HEADER) else list(r) + [""] * (len(HEADER) - len(r)) for r in rows]
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([HEADER] + normalized)


def read_csv(path=CSV_FILE):
    with open(path, newline="", encoding="utf-8") as f:
        rows = []
        for r in csv.DictReader(f):
            r.setdefault("difficulty", "Medium")
            if not r["difficulty"]:
                r["difficulty"] = "Medium"
            r.setdefault("explanation", "")
            rows.append(r)
        return rows


def write_json(rows, path=JSON_FILE):
    payload = []
    for r in rows:
        padded = r if len(r) >= len(HEADER) else list(r) + [""] * (len(HEADER) - len(r))
        item = dict(zip(HEADER, padded))
        if not item["explanation"]:
            item.pop("explanation")
        payload.append(item)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def read_json(path=JSON_FILE):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
        for item in data:
            item.setdefault("difficulty", "Medium")
            item.setdefault("explanation", "")
        return data


def write_leaderboard(records, path=LEADERBOARD_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)


def read_leaderboard(path=LEADERBOARD_FILE):
    if not Path(path).exists():
        return []
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return []


def export_text_report(text, path):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return target
