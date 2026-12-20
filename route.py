# Decides what a comment on a question issue means:
#   "more"   -> post the next question in that track now
#   "answer" -> mark it (only while the issue is open)
#   "ignore" -> anything else, e.g. a comment on a closed issue
import os

body = os.environ["COMMENT_BODY"].strip().lower().rstrip("!. ")
state = os.environ["ISSUE_STATE"]
labels = os.environ["ISSUE_LABELS"]

track = "python" if "python-question" in labels else "sql"

if body in ("more", "more please", "next", "another"):
    kind = "more"
elif state == "open":
    kind = "answer"
else:
    kind = "ignore"

with open(os.environ["GITHUB_OUTPUT"], "a") as out:
    out.write("kind=" + kind + "\n")
    out.write("track=" + track + "\n")
    out.write("label=" + track + "-question\n")
print(kind, track)
