# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## The user writes the code

This is a learning project for the user's resume. They are new to this stack and must be able to explain every line in interviews.

- Don't write or fix `coach.py`, `server.py` or `test_coach.py` unless they explicitly ask. Explain the idea in plain words, set one small task, give hints first, then review what they wrote.
- Explain using their own code (`coach.py`, `due`, `review_state` and so on), not made-up examples like books: they asked for this on 27 December 2026. Showing the line that's needed is fine; they still type it into the file and explain it.
- Tick a box in `PLAN.md` only when the part works and the user has explained it.
- After each step, add its interview questions to `INTERVIEW_NOTES.md` under its phase and step, with short answers to say out loud. Always include any problem hit and how it was fixed, and move answered questions out of "Still to answer".
- After each phase, update `NOTES.md`, which teaches concepts; interview questions don't go there. Run any code sample before adding it. Leave section 9, "My own words", for the user to write unless they ask.

## Status

Check `PLAN.md` for the current phase. There is no build or lint step.

- Run: `python3 coach.py`. `coach.db` always lives next to `coach.py` (`DB_PATH`), whichever folder you start from.
- MCP server: `server.py`, registered in Claude Code as `dsa-coach` (user scope, so it works from any folder) and started with `.venv/bin/python`. Restart Claude Code after changing it. Never `print` to stdout in it.
- After changing the table's columns: delete `coach.db`. `CREATE TABLE IF NOT EXISTS` won't change an existing table, and the data is made up until Phase 4.

- Test: `python3 -m unittest -v` from the project folder. One test: `python3 -m unittest -v test_coach.TestSchedule.test_again_resets`.

## Planned architecture

An MCP server that gives Claude a record of the user's LeetCode attempts and a spaced-repetition schedule:

```
Claude -> server.py (MCP tools) -> coach.py (storage and scheduling) -> coach.db (SQLite)
```

- `coach.py` works and is tested without MCP. `server.py` only exposes its functions as three tools: `log_attempt`, `due_today` and `get_history`.
- Code calculates the review dates, never the LLM. Claude turns chat into structured fields and does the coaching.
- Every attempt is a new row. Never overwrite old attempts, because progress over time is worked out from them.
- A problem's streak, wait, ease and next review date are never stored: they are recalculated by replaying its ratings, oldest first, through `schedule`.
- `rating` is one of again, hard, good or easy (`RATINGS` in `coach.py`), and drives a simplified SM-2 schedule. The base rules are in `NOTES.md` section 5. The user's change: from the third success, "hard" multiplies the wait by 1.2 instead of by the ease.
- No embeddings or vector database unless real use shows that normal search misses useful notes (Phase 6).
- When coaching on a LeetCode problem, give hints only, never the full solution.

## Constraints

- Phases 1 and 2 use only the Python standard library. `python3 -m venv` fails on this machine until `python3-venv` is installed, which is a Phase 3 task.
- `coach.db` holds personal practice history and must stay out of git.
- `Reddit.md` is the thread that inspired the project. Don't copy code from the projects shared there: `interview-coach-MCP` has no license, and the NeetCode 150 script (shared in a later reply, not in the file) is GPL v3.
