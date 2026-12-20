# The two practice tracks. Everything that differs between SQL and Python lives here.
import json
import os

TRACKS = {
    "sql": {
        "prefix": "Q",
        "label": "sql-question",
        "bank": "questions/bank.json",
        "solved": "progress/solved.json",
        "reviews": "progress/reviews.json",
    },
    "python": {
        "prefix": "P",
        "label": "python-question",
        "bank": "questions/python_bank.json",
        "solved": "progress/python_solved.json",
        "reviews": "progress/python_reviews.json",
    },
}


def load_json(path, default):
    if os.path.exists(path):
        return json.load(open(path))
    return default


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def track_from_title(title):
    # "Q12 (review): ..." -> ("sql", 12)    "P3: ..." -> ("python", 3)
    first_word = title.split(":")[0].split()[0]
    for name, track in TRACKS.items():
        if first_word.startswith(track["prefix"]):
            return name, int(first_word[len(track["prefix"]):])
    raise ValueError("Can't tell which question this is: " + title)


def clean_phone_text(text):
    # Phone keyboards swap in curly quotes and odd spaces, which break code.
    swaps = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u00a0": " ", "\u2013": "-"}
    for old, new in swaps.items():
        text = text.replace(old, new)
    return text
