# Data practice from my phone (SQL + Python)

A free daily SQL and Python practice tool that runs on GitHub. Two questions arrive each day as GitHub Issues, you answer from your phone, and it marks your answer automatically.

## Who built this (honestly)

I'm Paul, an IT team lead in the UK learning data skills from the basics. I didn't write this code myself.
It was built by **Claude (Anthropic's AI)** from my prompts and ideas, as my own study guide: I described what I wanted, made the decisions, and use it every day to train.
The first SQL-only version was a build-along I did with Claude in November 2026; version 2 (Python track, 180 questions, two a day) was built entirely by Claude in December 2026.

So please don't read this as "Paul can build this". Read it as **a free training tool you can copy and use yourself**. If you're at the early stages like me, set up your own copy (below) and learn alongside it.

Every attempt I make, right or wrong, is logged in [`progress/log.md`](progress/log.md), mistakes included.

## How it works

1. **Two questions arrive each day.** At 1pm UK time my home server triggers a GitHub Action that opens one SQL question and one Python question as GitHub Issues. The GitHub mobile app notifies me.
2. **I reply with my answer** as a comment: SQL, or Python in a code block.
3. **It's marked automatically.** SQL runs against a small made-up ITAD (IT asset disposition) database in SQLite. Python runs in a separate process against the same data as CSV files (pandas). The result is compared with the expected one.
4. **It replies ✅ or ❌.** A wrong answer gets a hint (never the answer). A right answer closes the Issue.
5. **Want more?** Commenting `more` on a question I've finished posts the next one in that track straight away.
6. **Every attempt is committed** to `progress/`, with the time it took me.

### Two tracks, 90 questions each

| Track | Covers |
|---|---|
| SQL (Q1–90) | SELECT and filters, sorting, totals and GROUP BY, CASE and text/date functions, JOINs, subqueries and CTEs, window functions, real reports |
| Python (P1–90) | Basics, lists, dictionaries and loops, functions, then pandas: loading, exploring, cleaning messy data, groupby, merging, and a stock-take reconciliation |

### Review queue (spaced repetition)
Any question you get wrong comes back as a review 1 day, then 3 days, then 7 days after you get it right. Once you've passed all three reviews it counts as learned. Reviews come before new questions, but never two days running while new questions are waiting.


## Use it yourself

You need a free GitHub account and the GitHub mobile app. No server needed.

1. **Make your own copy:** click **Use this template** at the top of this page, then **Create a new repository** (public or private).
2. **Clear my progress:** in your copy, delete the files in `progress/` (they're my attempts, not yours). They're recreated on your first answer.
3. **Let Actions write** (the question labels are created automatically): in your copy go to **Settings → Actions → General → Workflow permissions**, choose **Read and write permissions**, and save.
4. **Turn on the daily post.** I trigger it from my home server at 1pm, so the workflow has no schedule. Add this under `on:` in `.github/workflows/daily-question.yml` (13:00 UTC; GitHub's scheduler can run late):
   ```
   schedule:
     - cron: "0 13 * * *"
   ```
   Or run it by hand any time: **Actions → Daily practice questions → Run workflow**.
5. **Answer** by replying to the Issue with your SQL, or Python in a code block. Comment `more` on a finished question to get the next one.

### Keep me posted

If you do set this up for yourself, I'd genuinely love to hear how you get on: where you started, what clicked, what you got stuck on. Open an Issue on this repo with a title starting **Progress update** and tell me (it won't interfere with my questions). We're learning the same things, so let's keep each other going.

The expected answers are stored only as hashes, so there are no spoilers in the repo. The private answer key and question generator aren't included.

## Design choices

- **Answers can't be peeked at.** The repo is public, so the expected results are stored only as SHA-256 hashes. The checker hashes my result and compares the two.
- **Marked on the result, not the wording.** Any query or code that gives the right result passes. Python results (numbers, lists, pandas tables) are turned into plain rows first, so SQL and Python share one fingerprint function.
- **Bad answers can't break anything.** SQL runs on a fresh in-memory database built from `schema.sql`. Python runs in its own process with a 30-second limit and without the GitHub token.
- **Safe against script injection.** My comment is passed to Python through an environment variable, never pasted straight into a shell command.
- **Phone-friendly.** Curly quotes from the phone keyboard are straightened before marking.
- **One open question per track.** If a question is still open, no new one is posted in that track.

## Files

| File | What it does |
|---|---|
| `schema.sql` | Builds the made-up ITAD tables: `assets`, `customers`, `jobs`, `job_assets` |
| `make_csvs.py` | Copies those tables into `data/*.csv` for the Python track |
| `data/` | The CSV files, plus deliberately messy data and a stock-take to reconcile |
| `questions/bank.json`, `questions/python_bank.json` | Questions, hints and hashed expected results |
| `tracks.py` | Settings shared by both tracks |
| `check.py` / `py_check.py` + `py_runner.py` | Mark an SQL / Python answer |
| `post_question.py` | Picks the next question for a track |
| `route.py` | Decides if a comment is an answer or a request for `more` |
| `mark.py` | Marks a reply, updates progress and the review queue, logs time taken |
| `.github/workflows/daily-question.yml` | Posts the daily questions |
| `.github/workflows/mark-answer.yml` | Marks replies, commits the attempt, closes the Issue if correct, handles `more` |
| `progress/` | Solved questions, review queues and the full attempt log |

## Try the checkers locally

```
python3 check.py 1 "SELECT * FROM assets"
python3 py_check.py 2 "answer = 1500 / 4"
```

## Licence

MIT: free to copy, change and share. See [`LICENSE`](LICENSE).
