import csv
import json
import os
import random
import time
import tkinter as tk
from collections import Counter
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "OOPMaster Pro | Question Bank & Attempting Scoring"
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(DATA_DIR, "oop_question_bank.json")
SCORES_FILE = os.path.join(DATA_DIR, "oop_quiz_scores.json")

THEMES = {
    "Royal Indigo": {
        "nav_bg": "#1e1b4b",
        "nav_fg": "#ffffff",
        "nav_btn_bg": "#312e81",
        "nav_btn_active": "#4f46e5",
        "accent": "#4f46e5",
        "accent_hover": "#4338ca",
        "accent_soft": "#eef2ff",
        "bg": "#f8fafc",
        "card_bg": "#ffffff",
        "card_border": "#e2e8f0",
        "text": "#0f172a",
        "muted": "#64748b",
        "success": "#16a34a",
        "success_soft": "#dcfce7",
        "warning": "#d97706",
        "warning_soft": "#fef3c7",
        "danger": "#dc2626",
        "danger_soft": "#fee2e2",
        "input_bg": "#ffffff",
        "row_alt": "#f1f5f9",
        "opt_bg": "#f8fafc",
        "opt_hover": "#eef2ff",
    },
    "Midnight Dark": {
        "nav_bg": "#090d16",
        "nav_fg": "#f8fafc",
        "nav_btn_bg": "#1e293b",
        "nav_btn_active": "#6366f1",
        "accent": "#6366f1",
        "accent_hover": "#818cf8",
        "accent_soft": "#1e1b4b",
        "bg": "#0f172a",
        "card_bg": "#1e293b",
        "card_border": "#334155",
        "text": "#f1f5f9",
        "muted": "#94a3b8",
        "success": "#22c55e",
        "success_soft": "#14532d",
        "warning": "#f59e0b",
        "warning_soft": "#78350f",
        "danger": "#ef4444",
        "danger_soft": "#7f1d1d",
        "input_bg": "#0f172a",
        "row_alt": "#162032",
        "opt_bg": "#0f172a",
        "opt_hover": "#1e1b4b",
    },
    "Emerald Slate": {
        "nav_bg": "#064e3b",
        "nav_fg": "#ffffff",
        "nav_btn_bg": "#065f46",
        "nav_btn_active": "#059669",
        "accent": "#059669",
        "accent_hover": "#047857",
        "accent_soft": "#ecfdf5",
        "bg": "#f8fafc",
        "card_bg": "#ffffff",
        "card_border": "#d1fae5",
        "text": "#0f172a",
        "muted": "#475569",
        "success": "#16a34a",
        "success_soft": "#dcfce7",
        "warning": "#d97706",
        "warning_soft": "#fef3c7",
        "danger": "#dc2626",
        "danger_soft": "#fee2e2",
        "input_bg": "#ffffff",
        "row_alt": "#f0fdf4",
        "opt_bg": "#f8fafc",
        "opt_hover": "#ecfdf5",
    },
    "Ocean Cobalt": {
        "nav_bg": "#0c4a6e",
        "nav_fg": "#ffffff",
        "nav_btn_bg": "#075985",
        "nav_btn_active": "#0284c7",
        "accent": "#0284c7",
        "accent_hover": "#0369a1",
        "accent_soft": "#e0f2fe",
        "bg": "#f8fafc",
        "card_bg": "#ffffff",
        "card_border": "#bae6fd",
        "text": "#0f172a",
        "muted": "#475569",
        "success": "#16a34a",
        "success_soft": "#dcfce7",
        "warning": "#d97706",
        "warning_soft": "#fef3c7",
        "danger": "#dc2626",
        "danger_soft": "#fee2e2",
        "input_bg": "#ffffff",
        "row_alt": "#f0f9ff",
        "opt_bg": "#f8fafc",
        "opt_hover": "#e0f2fe",
    },
}

DEFAULT_OOP_QUESTIONS = [
    # ==================== 1. CLASSES (10 MCQs) ====================
    {
        "id": 1,
        "category": "Classes",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "Which keyword is used to define a new class in Python?",
        "options": ["class", "struct", "object", "define"],
        "answer": "class",
        "explanation": "In Python, the 'class' keyword is used to create a user-defined class blueprint."
    },
    {
        "id": 2,
        "category": "Classes",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What is the primary purpose of the __init__ method in a Python class?",
        "options": [
            "To initialize a newly created object's attributes",
            "To destroy an object when it goes out of scope",
            "To allocate raw memory before object creation",
            "To convert an object into a string representation"
        ],
        "answer": "To initialize a newly created object's attributes",
        "explanation": "__init__ is the initializer method automatically invoked after __new__ creates the instance."
    },
    {
        "id": 3,
        "category": "Classes",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What does the 'self' parameter represent inside an instance method?",
        "options": [
            "The current instance of the class",
            "The parent superclass",
            "A global static variable",
            "The class definition itself"
        ],
        "answer": "The current instance of the class",
        "explanation": "'self' refers to the specific object instance on which the method is being called."
    },
    {
        "id": 4,
        "category": "Classes",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What is the key difference between @classmethod and @staticmethod in Python?",
        "options": [
            "@classmethod receives 'cls' as first argument; @staticmethod receives no implicit first argument",
            "@staticmethod can modify class state directly; @classmethod cannot",
            "@classmethod cannot be called on an instance; @staticmethod can",
            "There is no difference; they are exact aliases"
        ],
        "answer": "@classmethod receives 'cls' as first argument; @staticmethod receives no implicit first argument",
        "explanation": "@classmethod binds to the class (receiving cls), whereas @staticmethod acts like a plain function namespaced inside the class."
    },
    {
        "id": 5,
        "category": "Classes",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What happens if a mutable list is defined as a class attribute (items = []) and appended to via self.items.append(1)?",
        "options": [
            "All instances of the class see the modified list unless shadowed on the instance",
            "Python automatically creates a deep copy per instance",
            "An AttributeError is raised at runtime",
            "Only the current instance sees the change"
        ],
        "answer": "All instances of the class see the modified list unless shadowed on the instance",
        "explanation": "Mutating a mutable class attribute in-place modifies the shared list object stored in the class namespace."
    },
    {
        "id": 6,
        "category": "Classes",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What is the primary benefit of defining __slots__ = ('x', 'y') in a Python class?",
        "options": [
            "Reduces per-instance memory overhead by avoiding __dict__ creation",
            "Makes all attributes read-only constants",
            "Automatically generates comparison methods",
            "Enables multiple inheritance without MRO conflicts"
        ],
        "answer": "Reduces per-instance memory overhead by avoiding __dict__ creation",
        "explanation": "__slots__ reserves fixed space for specified attributes and prevents dynamic __dict__ allocation per instance."
    },
    {
        "id": 7,
        "category": "Classes",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "In Python's object model, what is the default metaclass of all new-style classes?",
        "options": ["type", "object", "abc.ABCMeta", "class"],
        "answer": "type",
        "explanation": "Every class in Python is an instance of 'type' (its metaclass), while 'object' is the base class in inheritance."
    },
    {
        "id": 8,
        "category": "Classes",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "Which method actually allocates and returns a new instance before __init__ runs?",
        "options": ["__new__", "__create__", "__alloc__", "__build__"],
        "answer": "__new__",
        "explanation": "__new__(cls, *args, **kwargs) is a static method responsible for creating and returning the new instance."
    },
    {
        "id": 9,
        "category": "Classes",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "In Python's descriptor protocol, what distinguishes a data descriptor from a non-data descriptor?",
        "options": [
            "A data descriptor defines __set__ or __delete__ (in addition to __get__)",
            "A data descriptor only defines __get__",
            "A non-data descriptor has higher precedence than instance __dict__",
            "Data descriptors can only be attached to metaclasses"
        ],
        "answer": "A data descriptor defines __set__ or __delete__ (in addition to __get__)",
        "explanation": "Data descriptors implement __set__ and/or __delete__ and take precedence over an instance's __dict__ during lookup."
    },
    {
        "id": 10,
        "category": "Classes",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "What happens if __new__ returns an instance of a DIFFERENT class than 'cls'?",
        "options": [
            "Python skips calling cls.__init__ on the returned object",
            "Python forces cls.__init__ to run anyway",
            "A TypeError is immediately raised",
            "The returned object is automatically cast to cls"
        ],
        "answer": "Python skips calling cls.__init__ on the returned object",
        "explanation": "Python's type.__call__ only invokes __init__ if __new__ returns an instance of 'cls' (or a subclass of 'cls')."
    },

    # ==================== 2. INHERITANCE (10 MCQs) ====================
    {
        "id": 11,
        "category": "Inheritance",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What does inheritance allow a subclass (child class) to do?",
        "options": [
            "Reuse and extend attributes and methods from a parent class",
            "Hide all methods of the parent class permanently",
            "Prevent any further subclassing by default",
            "Run without ever creating an object"
        ],
        "answer": "Reuse and extend attributes and methods from a parent class",
        "explanation": "Inheritance establishes an 'is-a' relationship allowing child classes to inherit and specialize parent behavior."
    },
    {
        "id": 12,
        "category": "Inheritance",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "Which built-in function checks whether an object is an instance of a class or its subclasses?",
        "options": ["isinstance()", "issubclass()", "typeof()", "hasattr()"],
        "answer": "isinstance()",
        "explanation": "isinstance(obj, ClassInfo) returns True if obj is an instance of ClassInfo or any subclass thereof."
    },
    {
        "id": 13,
        "category": "Inheritance",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What type of inheritance occurs when a class inherits from more than one parent class?",
        "options": [
            "Multiple inheritance",
            "Multilevel inheritance",
            "Single inheritance",
            "Encapsulated inheritance"
        ],
        "answer": "Multiple inheritance",
        "explanation": "Multiple inheritance occurs when a class derives from two or more base classes, e.g., class C(A, B)."
    },
    {
        "id": 14,
        "category": "Inheritance",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What does super() return in Python 3?",
        "options": [
            "A proxy object that delegates method calls to the next class in the MRO",
            "A direct reference to the first parent class only",
            "A copy of the parent class dictionary",
            "Always the built-in 'object' class"
        ],
        "answer": "A proxy object that delegates method calls to the next class in the MRO",
        "explanation": "super() returns a dynamic proxy object that follows the instance's Method Resolution Order (MRO)."
    },
    {
        "id": 15,
        "category": "Inheritance",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "Which attribute displays the Method Resolution Order tuple of a class in Python?",
        "options": ["ClassName.__mro__", "ClassName.__parents__", "ClassName.__bases_order__", "ClassName.__hierarchy__"],
        "answer": "ClassName.__mro__",
        "explanation": "ClassName.__mro__ returns the tuple of classes searched in order during attribute lookup."
    },
    {
        "id": 16,
        "category": "Inheritance",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "In a diamond inheritance hierarchy (D inherits from B and C; B and C inherit from A), how does Python resolve method lookup?",
        "options": [
            "Using C3 Linearization (D -> B -> C -> A -> object)",
            "Depth-first search visiting A twice (D -> B -> A -> C -> A)",
            "Breadth-first search ignoring B",
            "It raises a DiamondConflictError"
        ],
        "answer": "Using C3 Linearization (D -> B -> C -> A -> object)",
        "explanation": "Python uses C3 superclass linearization so each ancestor appears once while preserving local precedence and monotonicity."
    },
    {
        "id": 17,
        "category": "Inheritance",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What is the key difference between composition ('has-a') and inheritance ('is-a')?",
        "options": [
            "Composition embeds objects of other classes as attributes rather than subclassing them",
            "Composition requires multiple inheritance to work",
            "Inheritance offers looser coupling than composition",
            "Composition cannot access methods of contained objects"
        ],
        "answer": "Composition embeds objects of other classes as attributes rather than subclassing them",
        "explanation": "Composition builds complex functionality by combining objects ('has-a'), reducing tight coupling compared to deep inheritance."
    },
    {
        "id": 18,
        "category": "Inheritance",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "What exception does Python raise if a class hierarchy violates C3 linearization monotonicity (e.g., class C(X, Y) where X(A, B) and Y(B, A))?",
        "options": [
            "TypeError: Cannot create a consistent method resolution order (MRO)",
            "SyntaxError: Invalid base class order",
            "InheritanceError: Circular MRO detected",
            "RuntimeError: Recursion depth exceeded"
        ],
        "answer": "TypeError: Cannot create a consistent method resolution order (MRO)",
        "explanation": "When no valid C3 linearization exists due to conflicting base orders, Python raises a TypeError at class creation time."
    },
    {
        "id": 19,
        "category": "Inheritance",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "Why should classes designed for cooperative multiple inheritance accept **kwargs in __init__ and forward them to super().__init__(**kwargs)?",
        "options": [
            "So intermediate classes in the MRO can peel off their own arguments and pass remaining ones onward",
            "Because super() does not support positional arguments in Python 3",
            "To prevent object.__init__ from ever being called",
            "Because **kwargs disables MRO caching"
        ],
        "answer": "So intermediate classes in the MRO can peel off their own arguments and pass remaining ones onward",
        "explanation": "In cooperative multiple inheritance, a class doesn't know which sibling precedes or follows it in MRO, so **kwargs ensures clean forwarding."
    },
    {
        "id": 20,
        "category": "Inheritance",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "Which hook method introduced in PEP 487 is automatically called on a parent class whenever it is subclassed?",
        "options": ["__init_subclass__", "__on_inherit__", "__subclasshook__", "__derive__"],
        "answer": "__init_subclass__",
        "explanation": "__init_subclass__(cls, **kwargs) is invoked on the base class whenever a new subclass is created, without needing a custom metaclass."
    },

    # ==================== 3. POLYMORPHISM (9 MCQs) ====================
    {
        "id": 21,
        "category": "Polymorphism",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What does the term 'Polymorphism' mean in Object-Oriented Programming?",
        "options": [
            "The ability of different objects to respond to the same interface/method name in their own way",
            "Restricting a class to have only one method",
            "Copying all data from one object into another",
            "Converting private variables into global variables"
        ],
        "answer": "The ability of different objects to respond to the same interface/method name in their own way",
        "explanation": "Polymorphism ('many forms') allows a unified interface to operate on objects of different types."
    },
    {
        "id": 22,
        "category": "Polymorphism",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What is method overriding?",
        "options": [
            "A subclass providing its own implementation of a method already defined in its parent class",
            "Defining two variables with different names in the same scope",
            "Calling a private method from outside the class",
            "Deleting a method from the parent class at runtime"
        ],
        "answer": "A subclass providing its own implementation of a method already defined in its parent class",
        "explanation": "Method overriding enables runtime polymorphism by replacing inherited behavior in a derived class."
    },
    {
        "id": 23,
        "category": "Polymorphism",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "Which built-in Python function demonstrates polymorphism by working on strings, lists, tuples, and dictionaries?",
        "options": ["len()", "id()", "dir()", "pass"],
        "answer": "len()",
        "explanation": "len() delegates to each object's __len__() implementation, returning item counts across diverse data structures."
    },
    {
        "id": 24,
        "category": "Polymorphism",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What is 'Duck Typing' in Python?",
        "options": [
            "Determining an object's suitability by the presence of required methods/attributes rather than its explicit class",
            "Enforcing strict compile-time type checking on all parameters",
            "Requiring every class to inherit from a common Duck base class",
            "Converting all numeric types into strings automatically"
        ],
        "answer": "Determining an object's suitability by the presence of required methods/attributes rather than its explicit class",
        "explanation": "'If it walks like a duck and quacks like a duck, it's a duck' — behavior matters more than inheritance hierarchy."
    },
    {
        "id": 25,
        "category": "Polymorphism",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "How is operator overloading implemented in Python classes?",
        "options": [
            "By defining special dunder methods like __add__, __sub__, or __mul__",
            "By using the 'operator' keyword before a function",
            "Python does not support operator overloading",
            "By subclassing int or float"
        ],
        "answer": "By defining special dunder methods like __add__, __sub__, or __mul__",
        "explanation": "Special methods such as __add__ allow built-in operators like '+' to work polymorphically on custom objects."
    },
    {
        "id": 26,
        "category": "Polymorphism",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What happens in Python if you define two methods with the exact same name in the same class body without decorators?",
        "options": [
            "The second definition silently overwrites the first one in the class namespace",
            "Python automatically dispatches based on argument count",
            "A DuplicateMethodError is raised",
            "Both methods execute sequentially"
        ],
        "answer": "The second definition silently overwrites the first one in the class namespace",
        "explanation": "Python doesn't support traditional static signature-based overloading; later definitions rebind the same attribute name."
    },
    {
        "id": 27,
        "category": "Polymorphism",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "Which standard library decorator enables single-dispatch generic functions (overloading by first argument type) in Python?",
        "options": [
            "@functools.singledispatch",
            "@itertools.dispatch",
            "@typing.overload_runtime",
            "@abc.polymorphic"
        ],
        "answer": "@functools.singledispatch",
        "explanation": "@functools.singledispatch (and @singledispatchmethod for methods) dynamically routes calls based on the first argument's type."
    },
    {
        "id": 28,
        "category": "Polymorphism",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "According to the Liskov Substitution Principle (LSP), how must a subclass method's preconditions and postconditions behave relative to its superclass?",
        "options": [
            "Preconditions cannot be strengthened, and postconditions cannot be weakened",
            "Preconditions must be stricter, and postconditions must be weaker",
            "Both preconditions and postconditions must be completely removed",
            "Return types must be unrelated to the superclass return type"
        ],
        "answer": "Preconditions cannot be strengthened, and postconditions cannot be weakened",
        "explanation": "LSP guarantees a subtype can safely substitute its base type without breaking caller expectations."
    },
    {
        "id": 29,
        "category": "Polymorphism",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "If class A defines __add__ and returns NotImplemented when given an unsupported operand of class B, what does Python try next?",
        "options": [
            "Python calls B.__radd__(b, a) before raising TypeError",
            "Python immediately raises TypeError without checking B",
            "Python converts both operands to strings",
            "Python returns None"
        ],
        "answer": "Python calls B.__radd__(b, a) before raising TypeError",
        "explanation": "Returning NotImplemented signals Python to fall back to the right-hand operand's reflected method (__radd__)."
    },

    # ==================== 4. ENCAPSULATION (9 MCQs) ====================
    {
        "id": 30,
        "category": "Encapsulation",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What is Encapsulation in OOP?",
        "options": [
            "Bundling data (attributes) and methods that operate on that data within a single unit while restricting direct access",
            "Creating multiple copies of the same class",
            "Inheriting from ten different base classes",
            "Writing all code in a single global function"
        ],
        "answer": "Bundling data (attributes) and methods that operate on that data within a single unit while restricting direct access",
        "explanation": "Encapsulation protects internal object state from unintended external modification and exposes controlled interfaces."
    },
    {
        "id": 31,
        "category": "Encapsulation",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "In Python, what is the naming convention for a 'protected' attribute intended for internal/subclass use?",
        "options": [
            "A single leading underscore (e.g., _balance)",
            "A trailing dollar sign (e.g., balance$)",
            "All uppercase letters (e.g., BALANCE)",
            "A leading hash symbol (e.g., #balance)"
        ],
        "answer": "A single leading underscore (e.g., _balance)",
        "explanation": "A single leading underscore signals to developers that an attribute is internal/protected by convention."
    },
    {
        "id": 32,
        "category": "Encapsulation",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "Which decorator allows a method in Python to be accessed like a read-only attribute?",
        "options": ["@property", "@attribute", "@getter", "@readonly"],
        "answer": "@property",
        "explanation": "@property turns a method into a managed attribute getter, enabling clean syntax while preserving validation."
    },
    {
        "id": 33,
        "category": "Encapsulation",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "How does Python transform an attribute named __secret inside a class named Vault?",
        "options": [
            "Name mangling renames it to _Vault__secret",
            "It encrypts the value in RAM",
            "It makes it completely impossible to access even inside Vault",
            "It deletes __secret after __init__ finishes"
        ],
        "answer": "Name mangling renames it to _Vault__secret",
        "explanation": "Double leading underscores trigger name mangling (_ClassName__attr) primarily to avoid accidental name clashes in subclasses."
    },
    {
        "id": 34,
        "category": "Encapsulation",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "If you define @property def age(self): ..., which decorator defines the setter for 'age'?",
        "options": ["@age.setter", "@setter.age", "@property.setter", "@set_age"],
        "answer": "@age.setter",
        "explanation": "A property object provides .setter and .deleter decorators bound to the property's name."
    },
    {
        "id": 35,
        "category": "Encapsulation",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What happens when you try to assign a value to a @property that has NO @<name>.setter defined?",
        "options": [
            "AttributeError: property '...' of '...' object has no setter",
            "It silently creates a new instance attribute shadowing the property",
            "ValueError: Read-only value",
            "The assignment succeeds normally"
        ],
        "answer": "AttributeError: property '...' of '...' object has no setter",
        "explanation": "Because @property is a data descriptor, attempting to set it without a fset handler raises an AttributeError."
    },
    {
        "id": 36,
        "category": "Encapsulation",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "What is the exact difference between __getattr__ and __getattribute__ in Python?",
        "options": [
            "__getattribute__ is called on EVERY attribute access; __getattr__ is called only when normal lookup fails",
            "__getattr__ is called before __dict__ lookup; __getattribute__ is a fallback",
            "__getattribute__ only works for class attributes",
            "They are identical in behavior"
        ],
        "answer": "__getattribute__ is called on EVERY attribute access; __getattr__ is called only when normal lookup fails",
        "explanation": "__getattribute__ intercepts all attribute lookups unconditionally, whereas __getattr__ runs only on AttributeError."
    },
    {
        "id": 37,
        "category": "Encapsulation",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "Inside __setattr__(self, name, value), why does writing 'self.name = value' cause a RecursionError?",
        "options": [
            "Because attribute assignment inside __setattr__ recursively invokes __setattr__ again",
            "Because self is immutable inside __setattr__",
            "Because Python forbids assigning strings to self",
            "Because __setattr__ runs in a separate thread"
        ],
        "answer": "Because attribute assignment inside __setattr__ recursively invokes __setattr__ again",
        "explanation": "Inside __setattr__, you must delegate to super().__setattr__(name, value) or object.__setattr__(self, name, value)."
    },
    {
        "id": 38,
        "category": "Encapsulation",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "How does @dataclass(frozen=True) enforce immutability/encapsulation in Python?",
        "options": [
            "It generates __setattr__ and __delattr__ methods that raise FrozenInstanceError",
            "It stores all fields in read-only C memory pages",
            "It converts all attributes into @staticmethod functions",
            "It prevents the class from having any methods"
        ],
        "answer": "It generates __setattr__ and __delattr__ methods that raise FrozenInstanceError",
        "explanation": "Frozen dataclasses intercept attribute mutation and deletion by raising dataclasses.FrozenInstanceError (a subclass of AttributeError)."
    },

    # ==================== 5. ABSTRACTION (9 MCQs) ====================
    {
        "id": 39,
        "category": "Abstraction",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What is Abstraction in Object-Oriented Programming?",
        "options": [
            "Hiding complex implementation details and exposing only essential features to the user",
            "Making every variable in a program global",
            "Duplicating code across multiple files",
            "Avoiding the use of classes and functions"
        ],
        "answer": "Hiding complex implementation details and exposing only essential features to the user",
        "explanation": "Abstraction focuses on 'what' an object does rather than 'how' it internally executes the task."
    },
    {
        "id": 40,
        "category": "Abstraction",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "Which built-in Python module provides infrastructure for defining Abstract Base Classes?",
        "options": ["abc", "abstract", "interface", "oop"],
        "answer": "abc",
        "explanation": "Python's standard 'abc' module provides ABC, ABCMeta, and @abstractmethod."
    },
    {
        "id": 41,
        "category": "Abstraction",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "Can you directly instantiate an abstract class that still has unimplemented @abstractmethod methods?",
        "options": [
            "No, Python raises a TypeError",
            "Yes, unimplemented methods simply return None",
            "Yes, if you pass abstract=True",
            "Only inside a try/except block where it succeeds"
        ],
        "answer": "No, Python raises a TypeError",
        "explanation": "Attempting to instantiate an ABC with abstract methods raises TypeError: Can't instantiate abstract class..."
    },
    {
        "id": 42,
        "category": "Abstraction",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "Can an Abstract Base Class (ABC) in Python contain concrete (fully implemented) methods alongside abstract methods?",
        "options": [
            "Yes, ABCs can mix concrete helper methods and @abstractmethod declarations",
            "No, every method in an ABC must be abstract",
            "Only if the concrete methods are @staticmethod",
            "Only in Python 2, not Python 3"
        ],
        "answer": "Yes, ABCs can mix concrete helper methods and @abstractmethod declarations",
        "explanation": "Abstract classes commonly implement shared template logic while requiring subclasses to implement abstract hooks."
    },
    {
        "id": 43,
        "category": "Abstraction",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "When combining @property and @abstractmethod in Python 3, what is the required decorator order?",
        "options": [
            "@property on top, followed immediately by @abstractmethod",
            "@abstractmethod on top, followed by @property",
            "Order does not matter at all",
            "They cannot be combined in Python"
        ],
        "answer": "@property on top, followed immediately by @abstractmethod",
        "explanation": "Python's documentation specifies @abstractmethod should be the innermost decorator immediately above def."
    },
    {
        "id": 44,
        "category": "Abstraction",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "Can a subclass call super().some_abstract_method() if the abstract method in the ABC has a default implementation body?",
        "options": [
            "Yes, abstract methods in Python can have code that subclasses invoke via super()",
            "No, abstract methods cannot contain any statements except 'pass'",
            "Calling super() on an abstract method raises NotImplementedError automatically",
            "It causes an infinite loop"
        ],
        "answer": "Yes, abstract methods in Python can have code that subclasses invoke via super()",
        "explanation": "Unlike Java interfaces without default methods, Python @abstractmethod bodies can contain shared base logic callable via super()."
    },
    {
        "id": 45,
        "category": "Abstraction",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "What does MyABC.register(ConcreteClass) do in Python's abc module?",
        "options": [
            "Registers ConcreteClass as a virtual subclass so isinstance/issubclass return True without inheritance or method checks",
            "Automatically injects all missing abstract methods into ConcreteClass",
            "Enforces strict method signature validation at registration time",
            "Converts ConcreteClass into an abstract class"
        ],
        "answer": "Registers ConcreteClass as a virtual subclass so isinstance/issubclass return True without inheritance or method checks",
        "explanation": "Virtual subclass registration satisfies isinstance() and issubclass() checks without appearing in __mro__ or verifying methods."
    },
    {
        "id": 46,
        "category": "Abstraction",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "How does typing.Protocol differ from abc.ABC for defining interfaces in modern Python?",
        "options": [
            "Protocol enables structural subtyping (static duck typing) without requiring explicit inheritance",
            "Protocol enforces runtime abstract method checks upon instantiation",
            "Protocol only works for built-in types like int and str",
            "ABC supports structural subtyping while Protocol requires nominal inheritance"
        ],
        "answer": "Protocol enables structural subtyping (static duck typing) without requiring explicit inheritance",
        "explanation": "typing.Protocol (PEP 544) supports structural subtyping where any class matching the method signatures satisfies the interface."
    },
    {
        "id": 47,
        "category": "Abstraction",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "Which special dunder method on an ABC customizes issubclass() checks for structural or custom interfaces?",
        "options": ["__subclasshook__", "__instancecheck__", "__interface__", "__protocol__"],
        "answer": "__subclasshook__",
        "explanation": "__subclasshook__(cls, subclass) lets an ABC dynamically determine if a class should be considered a subclass (e.g., collections.abc.Iterable)."
    },

    # ==================== 6. MAGIC METHODS & SOLID (8 MCQs) ====================
    {
        "id": 48,
        "category": "Magic Methods & SOLID",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What is the intended difference between __str__ and __repr__ in Python?",
        "options": [
            "__str__ is for readable end-user display; __repr__ is for unambiguous developer debugging",
            "__repr__ is only used by print(); __str__ is only used in exceptions",
            "__str__ must return an integer; __repr__ must return a boolean",
            "There is no difference between them"
        ],
        "answer": "__str__ is for readable end-user display; __repr__ is for unambiguous developer debugging",
        "explanation": "__repr__ aims to be unambiguous (ideally valid Python syntax), while __str__ prioritizes human readability."
    },
    {
        "id": 49,
        "category": "Magic Methods & SOLID",
        "difficulty": "Easy",
        "qtype": "MCQ",
        "question": "What does the 'S' in SOLID design principles stand for?",
        "options": [
            "Single Responsibility Principle",
            "Static Inheritance Principle",
            "Shared State Principle",
            "Sequential Execution Principle"
        ],
        "answer": "Single Responsibility Principle",
        "explanation": "The Single Responsibility Principle states that a class should have only one reason to change."
    },
    {
        "id": 50,
        "category": "Magic Methods & SOLID",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "Which two magic methods must a class implement to be used as a context manager with the 'with' statement?",
        "options": [
            "__enter__ and __exit__",
            "__open__ and __close__",
            "__start__ and __stop__",
            "__acquire__ and __release__"
        ],
        "answer": "__enter__ and __exit__",
        "explanation": "The context management protocol relies on __enter__() on block entry and __exit__(exc_type, exc_val, exc_tb) on exit."
    },
    {
        "id": 51,
        "category": "Magic Methods & SOLID",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "What does the Open/Closed Principle (OCP) in SOLID state?",
        "options": [
            "Software entities should be open for extension, but closed for modification",
            "All classes must be declared final and closed for inheritance",
            "Files opened in __init__ must be closed in __del__",
            "Public methods should be open while constructors remain closed"
        ],
        "answer": "Software entities should be open for extension, but closed for modification",
        "explanation": "OCP encourages adding new behavior via new subclasses/strategies rather than altering tested existing code."
    },
    {
        "id": 52,
        "category": "Magic Methods & SOLID",
        "difficulty": "Medium",
        "qtype": "MCQ",
        "question": "Which dunder method makes an instance of a class callable like a regular function (e.g., obj())?",
        "options": ["__call__", "__invoke__", "__exec__", "__run__"],
        "answer": "__call__",
        "explanation": "Defining __call__(self, *args, **kwargs) allows instances to be invoked using parentheses."
    },
    {
        "id": 53,
        "category": "Magic Methods & SOLID",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "In Python, what happens to an object's hashability if you define a custom __eq__ method without defining __hash__?",
        "options": [
            "Python sets __hash__ = None, making instances unhashable (unusable as dict keys or in sets)",
            "Python inherits object.__hash__ unchanged",
            "Python automatically hashes all instance attributes",
            "A SyntaxError occurs"
        ],
        "answer": "Python sets __hash__ = None, making instances unhashable (unusable as dict keys or in sets)",
        "explanation": "To preserve the hash invariant (a == b implies hash(a) == hash(b)), overriding __eq__ disables default __hash__."
    },
    {
        "id": 54,
        "category": "Magic Methods & SOLID",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "What does the Dependency Inversion Principle (DIP) advocate?",
        "options": [
            "High-level modules should not depend on low-level modules; both should depend on abstractions",
            "Low-level database drivers should import high-level UI controllers",
            "Every class must instantiate its own dependencies inside __init__",
            "Global singletons should replace all interfaces"
        ],
        "answer": "High-level modules should not depend on low-level modules; both should depend on abstractions",
        "explanation": "DIP decouples policy-level business logic from concrete implementation details using interfaces/ABCs."
    },
    {
        "id": 55,
        "category": "Magic Methods & SOLID",
        "difficulty": "Hard",
        "qtype": "MCQ",
        "question": "If __exit__ in a context manager returns a truthy value (True) when an exception occurred inside the 'with' block, what happens?",
        "options": [
            "The exception is suppressed and execution continues normally after the 'with' block",
            "The exception is re-raised twice",
            "Python terminates the interpreter immediately",
            "The 'with' block is re-executed from the beginning"
        ],
        "answer": "The exception is suppressed and execution continues normally after the 'with' block",
        "explanation": "Returning True from __exit__ tells Python the context manager handled the exception and it should not propagate."
    }
]


class OOPQuizPlatform:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.minsize(1060, 680)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry("1280x800")

        self.theme_names = list(THEMES.keys())
        self.theme_idx = 0
        self.active_page = "Attempt Quiz"

        self.questions = self._load_questions()
        self.scores = self._load_scores()

        # Quiz runtime state
        self.quiz_active = False
        self.quiz_pool = []
        self.quiz_index = 0
        self.user_answers = {}
        self.skipped_indices = set()
        self.timer_seconds = 30
        self.timer_job = None
        self.quiz_start_ts = 0.0
        self.current_shuffled_options = {}

        # Filter & control variables
        self.student_var = tk.StringVar(value="ahmed")
        self.cat_var = tk.StringVar(value="All")
        self.diff_var = tk.StringVar(value="All")
        self.mode_var = tk.StringVar(value="Exam")
        self.count_var = tk.StringVar(value="All")
        self.shuffle_q_var = tk.BooleanVar(value=True)
        self.shuffle_opt_var = tk.BooleanVar(value=True)
        self.timer_enabled_var = tk.BooleanVar(value=True)
        self.selected_opt_var = tk.StringVar(value="")

        # Question Bank search/filter vars
        self.bank_search_var = tk.StringVar(value="")
        self.bank_cat_var = tk.StringVar(value="All")
        self.bank_diff_var = tk.StringVar(value="All")

        # Leaderboard filter vars
        self.board_search_var = tk.StringVar(value="")

        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self._bind_shortcuts()
        self._build_shell()
        self.switch_page("Attempt Quiz")

    @property
    def t(self):
        return THEMES[self.theme_names[self.theme_idx]]

    # -------------------- DATA PERSISTENCE --------------------
    def _load_questions(self):
        if os.path.exists(QUESTIONS_FILE):
            try:
                with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list) and len(data) >= 50:
                    return data
                # Merge existing custom questions with full 55 OOP bank
                existing_texts = {q.get("question", "").strip().lower() for q in data if isinstance(q, dict)}
                merged = list(data) if isinstance(data, list) else []
                next_id = max([q.get("id", 0) for q in merged] + [0]) + 1
                for item in DEFAULT_OOP_QUESTIONS:
                    if item["question"].strip().lower() not in existing_texts:
                        copy_item = dict(item)
                        copy_item["id"] = next_id
                        next_id += 1
                        merged.append(copy_item)
                self._save_questions(merged)
                return merged
            except Exception:
                pass
        self._save_questions(DEFAULT_OOP_QUESTIONS)
        return [dict(q) for q in DEFAULT_OOP_QUESTIONS]

    def _save_questions(self, questions=None):
        target = questions if questions is not None else self.questions
        try:
            with open(QUESTIONS_FILE, "w", encoding="utf-8") as f:
                json.dump(target, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def _load_scores(self):
        if os.path.exists(SCORES_FILE):
            try:
                with open(SCORES_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []

    def _save_scores(self):
        try:
            with open(SCORES_FILE, "w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def _all_categories(self):
        cats = sorted({q.get("category", "General") for q in self.questions})
        return ["All"] + cats

    # -------------------- SHORTCUTS --------------------
    def _bind_shortcuts(self):
        self.root.bind("<Key-1>", lambda e: self._shortcut_option(0, e))
        self.root.bind("<Key-2>", lambda e: self._shortcut_option(1, e))
        self.root.bind("<Key-3>", lambda e: self._shortcut_option(2, e))
        self.root.bind("<Key-4>", lambda e: self._shortcut_option(3, e))
        self.root.bind("<Key-t>", lambda e: self._shortcut_tf("True", e))
        self.root.bind("<Key-T>", lambda e: self._shortcut_tf("True", e))
        self.root.bind("<Key-f>", lambda e: self._shortcut_tf("False", e))
        self.root.bind("<Key-F>", lambda e: self._shortcut_tf("False", e))
        self.root.bind("<Return>", lambda e: self._shortcut_next(e))
        self.root.bind("<Key-s>", lambda e: self._shortcut_skip(e))
        self.root.bind("<Key-S>", lambda e: self._shortcut_skip(e))

    def _is_typing(self, event):
        return isinstance(event.widget, (tk.Entry, tk.Text, ttk.Entry, ttk.Combobox))

    def _shortcut_option(self, idx, event):
        if self._is_typing(event) or not self.quiz_active or self.active_page != "Attempt Quiz":
            return
        opts = self.current_shuffled_options.get(self.quiz_index, [])
        if 0 <= idx < len(opts):
            self._select_option(opts[idx])

    def _shortcut_tf(self, val, event):
        if self._is_typing(event) or not self.quiz_active or self.active_page != "Attempt Quiz":
            return
        opts = self.current_shuffled_options.get(self.quiz_index, [])
        for o in opts:
            if o.strip().lower() == val.lower():
                self._select_option(o)
                break

    def _shortcut_next(self, event):
        if self._is_typing(event) or not self.quiz_active or self.active_page != "Attempt Quiz":
            return
        self._next_question()

    def _shortcut_skip(self, event):
        if self._is_typing(event) or not self.quiz_active or self.active_page != "Attempt Quiz":
            return
        self._skip_question()

    # -------------------- SHELL & THEME --------------------
    def _configure_ttk_styles(self):
        c = self.t
        self.root.configure(bg=c["bg"])
        self.style.configure(
            "Modern.Treeview",
            background=c["card_bg"],
            foreground=c["text"],
            fieldbackground=c["card_bg"],
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Modern.Treeview.Heading",
            background=c["nav_bg"],
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 8),
        )
        self.style.map("Modern.Treeview", background=[("selected", c["accent"])], foreground=[("selected", "#ffffff")])
        self.style.configure("TCombobox", padding=5, font=("Segoe UI", 10))
        self.style.configure(
            "Accent.Horizontal.TProgressbar",
            troughcolor=c["card_border"],
            background=c["accent"],
            thickness=10,
        )

    def _build_shell(self):
        for w in self.root.winfo_children():
            w.destroy()
        self._configure_ttk_styles()
        c = self.t

        # Top Website Navigation Bar
        self.navbar = tk.Frame(self.root,)