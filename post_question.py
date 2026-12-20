# Picks today's question for one track and writes title.txt and body.txt.
# Usage: python3 post_question.py sql    or    python3 post_question.py python
import os
import sqlite3
import sys
from datetime import date

from tracks import TRACKS, load_json

track_name = sys.argv[1] if len(sys.argv) > 1 else "sql"
# "more" = an extra question you asked for by commenting "more": a new question, not a review.
wants_more = "--more" in sys.argv
track = TRACKS[track_name]

bank = load_json(track["bank"], [])
solved = load_json(track["solved"], [])
reviews = load_json(track["reviews"], {})
today = date.today().isoformat()

for old in ["title.txt", "body.txt"]:
    if os.path.exists(old):
        os.remove(old)

# 1. Is a review due? Lowest question number first.
review_id = None
for key in sorted(reviews, key=int):
    due = reviews[key]["due"]
    if due is not None and due <= today:
        review_id = int(key)
        break

new_question = None
for q in bank:
    if q["id"] not in solved:
        new_question = q
        break

# 2. Reviews come first, but never two days running while new questions are waiting,
#    so a review that keeps coming back can't block new questions forever.
#    LAST_TITLE is the title of the last question posted in this track (the workflow passes it in).
last_was_review = "(review)" in os.environ.get("LAST_TITLE", "")
next_question = None
label = ""
if wants_more:
    review_id = None
if review_id is not None and not (last_was_review and new_question is not None):
    for q in bank:
        if q["id"] == review_id:
            next_question = q
    label = " (review)"
else:
    next_question = new_question

if next_question is None:
    print("Nothing left to post for " + track_name + "!")
    sys.exit(0)

qid = track["prefix"] + str(next_question["id"])
title = qid + label + ": " + next_question["question"]
body = "**" + track_name.upper().replace("PYTHON", "Python") + " · Level " + str(next_question["level"]) + "**"
if label:
    body = body + " · 🔁 Review: you got this one wrong before."
body = body + "\n\n" + next_question["question"] + "\n\n"

if track_name == "sql":
    tables = next_question.get("tables", ["assets"])
    body = body + "Reply with just your SQL as a comment."
    con = sqlite3.connect(":memory:")
    con.executescript(open("schema.sql").read())
    for table in tables:
        columns = [row[1] for row in con.execute("PRAGMA table_info(" + table + ")")]
        body = body + "\n\nTable `" + table + "`: `" + "`, `".join(columns) + "`"
else:
    if next_question.get("preload"):
        body = body + ("Already loaded for you: `pd` (pandas) and the tables `assets`, `jobs`, "
                       "`customers` and `job_assets` as DataFrames.\n\n")
    if next_question.get("setup"):
        body = body + "Already set up for you:\n```python\n" + next_question["setup"].strip() + "\n```\n\n"
    if next_question.get("check") == "stdout":
        body = body + "Reply with your Python in a code block. This one is marked on what it **prints**."
    else:
        body = body + "Reply with your Python in a code block. Put your result in a variable called `answer`."
    body = body + "\n\n" + "Tip: start your reply with three backticks and python, end with three backticks, so your spaces are kept."

open("title.txt", "w").write(title)
open("body.txt", "w").write(body)
print("Picked " + qid + label)
