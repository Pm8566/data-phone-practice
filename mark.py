import json
import os
from datetime import datetime, timezone, date, timedelta

import check
import py_check
from tracks import TRACKS, load_json, save_json, track_from_title, clean_phone_text

os.makedirs("progress", exist_ok=True)  # a fresh copy (someone else's) may have no progress folder yet

INTERVALS = [1, 3, 7]  # days until each review

title = os.environ["ISSUE_TITLE"]
comment = clean_phone_text(os.environ["COMMENT_BODY"])

# "Q1 (review): ..." -> ("sql", 1)    "P4: ..." -> ("python", 4)
track_name, question_id = track_from_title(title)
track = TRACKS[track_name]

# Drop the ``` lines of a code block, keep everything else (including Python's indentation).
lines = []
for line in comment.splitlines():
    if not line.strip().startswith("```"):
        lines.append(line)
answer = "\n".join(lines).strip("\n")
if track_name == "sql":
    answer = answer.strip()

if track_name == "sql":
    ok, message = check.check(question_id, answer)
else:
    ok, message = py_check.check(question_id, answer)

solved = load_json(track["solved"], [])
if ok and question_id not in solved:
    solved.append(question_id)
with open(track["solved"], "w") as f:
    json.dump(solved, f)

# Review queue: a wrong answer brings the question back 1, 3, then 7 days after it's right again.
reviews = load_json(track["reviews"], {})
key = str(question_id)
if not ok:
    reviews[key] = {"step": 0, "due": None}
elif key in reviews:
    step = reviews[key]["step"]
    if step < len(INTERVALS):
        due = date.today() + timedelta(days=INTERVALS[step])
        reviews[key] = {"step": step + 1, "due": due.isoformat()}
    else:
        del reviews[key]
save_json(track["reviews"], reviews)

# Minutes from question posted to this answer
minutes = "?"
if os.environ.get("ISSUE_CREATED") and os.environ.get("COMMENT_CREATED"):
    posted = datetime.fromisoformat(os.environ["ISSUE_CREATED"].replace("Z", "+00:00"))
    answered = datetime.fromisoformat(os.environ["COMMENT_CREATED"].replace("Z", "+00:00"))
    minutes = str(round((answered - posted).total_seconds() / 60))

now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
result = "CORRECT" if ok else "WRONG"
one_line = answer.replace("`", "'").replace("\n", " ⏎ ")
with open("progress/log.md", "a") as log:
    log.write("- " + now + " | " + track["prefix"] + str(question_id) + " | " + result + " | " + minutes + " min | `" + one_line + "`\n")

reply = ("✅ " if ok else "❌ ") + message
if ok:
    reply = reply + "\n\nWant another one now? Comment **more** on this issue."

open("reply.txt", "w").write(reply)
open("result.txt", "w").write(result)
