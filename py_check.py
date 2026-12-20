# Checks a Python answer: runs it safely in a separate process, then compares
# a fingerprint of the result with the stored one (same idea as check.py for SQL).
import json
import os
import subprocess
import sys
import tempfile

from check import fingerprint

PRELOAD = (
    "import pandas as pd\n"
    "assets = pd.read_csv('data/assets.csv')\n"
    "jobs = pd.read_csv('data/jobs.csv')\n"
    "customers = pd.read_csv('data/customers.csv')\n"
    "job_assets = pd.read_csv('data/job_assets.csv')\n"
)


def setup_code(question):
    code = PRELOAD if question.get("preload") else ""
    return code + question.get("setup", "")


def run_python(question, code):
    with tempfile.TemporaryDirectory() as tmp:
        setup_file = os.path.join(tmp, "setup.py")
        code_file = os.path.join(tmp, "answer.py")
        result_file = os.path.join(tmp, "result.json")
        open(setup_file, "w").write(setup_code(question))
        open(code_file, "w").write(code)
        # Only pass the bare minimum to the answer, never the GitHub token.
        env = {"PATH": os.environ.get("PATH", ""), "HOME": tmp, "PYTHONIOENCODING": "utf-8"}
        try:
            subprocess.run([sys.executable, "py_runner.py", setup_file, code_file, result_file],
                           env=env, timeout=30, capture_output=True)
        except subprocess.TimeoutExpired:
            return {"error": "Your code took longer than 30 seconds (an endless loop?)."}
        if not os.path.exists(result_file):
            return {"error": "Your code crashed before it finished."}
        return json.load(open(result_file))


def result_fingerprint(question, result):
    if question.get("check") == "stdout":
        lines = [line.rstrip() for line in result["stdout"].strip().splitlines()]
        return fingerprint([[line] for line in lines], True)
    return fingerprint(result["rows"], question["ordered"])


def check(question_id, code):
    bank = json.load(open("questions/python_bank.json"))
    question = None
    for q in bank:
        if q["id"] == question_id:
            question = q
    result = run_python(question, code)
    hint = "Hint: " + question["hint"]
    if result.get("error"):
        return False, "Your code didn't run: " + result["error"] + ". " + hint
    if question.get("check") != "stdout" and not result["has_answer"]:
        return False, "I couldn't find a variable called answer. Put your result in it, like answer = ... " + hint
    if result_fingerprint(question, result) == question["fingerprint"]:
        return True, "Correct!"
    return False, "Not quite. " + hint


if __name__ == "__main__":
    ok, message = check(int(sys.argv[1]), sys.argv[2])
    print("CORRECT" if ok else "WRONG", "-", message)
