"""Custom decorator that counts calls. Frontend/main.py prints the count when the console program exits."""
from functools import wraps

calls = 0                                                   # global counter


def logged(func):                                           # custom decorator
    @wraps(func)
    def wrapper(*args, **kwargs):
        global calls                                        # global keyword
        calls += 1
        return func(*args, **kwargs)
    return wrapper
