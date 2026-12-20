# Data practice from my phone (SQL + Python)

A small automation I built to practise SQL and Python every day from my phone, using GitHub Issues as the interface and GitHub Actions to mark my answers.

I'm learning from the basics, so this repo is an honest log of that, mistakes included. Every attempt (right or wrong) is recorded in [`progress/log.md`](progress/log.md).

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
Any question I get wrong comes back as a review 1 day, then 3 days, then 7 days after I get it right. Once I've passed all three reviews it counts as learned. Reviews come before new questions, but never two days running while new questions are waiting.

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
