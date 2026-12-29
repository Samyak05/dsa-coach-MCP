# dsa-coach-MCP

A LeetCode practice coach that lives inside [Claude Code](https://claude.com/claude-code). It remembers every problem I attempt, what went wrong, and when each problem is due for review, using spaced repetition.

Jump to [Installation](#installation) to set it up, or [Usage](#usage) to see how to talk to it.

## Why I built it

When I practise DSA with an AI assistant, every new session starts from zero. It doesn't know which problems I struggled with last week, which mistakes I keep making, or what I should revise today. Keeping a markdown file of mistakes by hand gets messy, and I forget to update it.

This project gives Claude a small memory and a review schedule. After a problem, I tell Claude how it went in plain English. Claude saves it as a structured record, and the code works out when I should see that problem again. The next day I ask "what should I review today?" and get a real answer.

## How it works

```
Me (chat) -> Claude Code -> server.py (MCP tools) -> coach.py (storage and scheduling) -> coach.db (SQLite)
```

- **`server.py`** is an [MCP](https://modelcontextprotocol.io) server. It exposes three tools that Claude can call.
- **`coach.py`** does the real work: it saves attempts, checks the input, and calculates review dates. It works and is tested without MCP.
- **`coach.db`** is a local SQLite file. It stays on my machine and is not in this repo.

Two rules shaped the design:

1. **The code calculates review dates, never the AI.** Claude turns my chat message into fields (problem number, topic, rating, mistake) and does the coaching. Dates come from the same plain function every time, so they are predictable and testable.
2. **Every attempt is a new row.** Old attempts are never overwritten. A problem's current state (streak, wait, ease, next review date) is not stored. It is recalculated by replaying that problem's ratings, oldest first, so the history is always the single source of truth.

## The tools

| Tool | What Claude uses it for |
| --- | --- |
| `log_attempt` | Save an attempt: problem number, title, topic, rating, and optionally the mistake and the lesson. Returns the next review date. |
| `due_today` | List the problems due today or overdue, most overdue first. |
| `get_history` | Show past attempts, optionally for one topic, including mistakes and lessons. |

The inputs are checked in code. A rating must be one of `again`, `hard`, `good` or `easy`. A topic must be one of 20 fixed categories (based on the NeetCode roadmap), such as `Sliding Window` or `1-d DP`. Spelling and case are fixed automatically (`two pointers` becomes `Two Pointers`). A wrong value is refused with a message that lists the allowed ones, so Claude can correct itself.

The server also gives Claude coaching rules: hints one at a time instead of full solutions, simple explanations, and asking me for the time and space complexity once I solve a problem.

## Example

> **Me:** I solved Longest Substring Without Repeating Characters, it was hard. My mistake was not enough practice with variable-length sliding windows.
>
> **Claude** calls `log_attempt(3, "Longest Substring Without Repeating Characters", "Sliding Window", "hard", mistake="...")` → next review tomorrow.
>
> **Me (next day):** What should I review today?
>
> **Claude** calls `due_today()` → problem 3 is due.

## The schedule

A simplified version of the SM-2 algorithm (the one Anki is based on). Each problem has a **streak** of successful reviews, a **wait** in days, and an **ease** that starts at 2.5.

| Rating | Effect |
| --- | --- |
| `again` (couldn't solve it) | Streak back to 0, wait 1 day, ease −0.20 |
| `hard` | Ease −0.15 |
| `good` | No change to ease |
| `easy` | Ease +0.15 |

For any rating except `again`, the wait is 1 day after the first success and 6 days after the second. From the third success on, it is the previous wait × ease. Ease never drops below 1.3.

**My change to SM-2:** from the third success on, `hard` multiplies the wait by 1.2 instead of by the ease. A problem I barely solved comes back soon, instead of disappearing for two weeks.

For example, one problem's history:

| Date | Rating | Streak | Wait | Ease | Next review |
| --- | --- | --- | --- | --- | --- |
| 1 Jan | good | 1 | 1 | 2.5 | 2 Jan |
| 2 Jan | good | 2 | 6 | 2.5 | 8 Jan |
| 8 Jan | hard | 3 | 7 | 2.35 | 15 Jan |
| 15 Jan | again | 0 | 1 | 2.15 | 16 Jan |

## Installation

These steps take about 5 minutes. They are written for Linux and macOS; Windows differences are noted where they matter.

### 1. What you need first

| Tool | Check it with | If it's missing |
| --- | --- | --- |
| Python 3.11 or later | `python3 --version` | [python.org/downloads](https://www.python.org/downloads/), or your package manager |
| Git | `git --version` | [git-scm.com](https://git-scm.com/downloads) |
| Claude Code | `claude --version` | [Claude Code setup guide](https://code.claude.com/docs/en/setup) |

On Debian or Ubuntu, Python's `venv` module is a separate package. Install it once:

```bash
sudo apt install python3-venv
```

### 2. Download the project

```bash
git clone https://github.com/Samyak05/dsa-coach-MCP.git
cd dsa-coach-MCP
```

### 3. Install the MCP library in a virtual environment

A virtual environment (`.venv`) keeps this project's library separate from the rest of your system.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On Windows, use `py -m venv .venv` and `.venv\Scripts\pip install -r requirements.txt`.

### 4. Check that it works

Run the tests. They don't need Claude or a database:

```bash
.venv/bin/python -m unittest -v
```

You should see `OK` at the end.

### 5. Connect it to Claude Code

Run this from inside the project folder. `$PWD` fills in the folder's full path, which Claude Code needs:

```bash
claude mcp add --scope user dsa-coach -- "$PWD/.venv/bin/python" "$PWD/server.py"
```

`--scope user` makes the coach available in every folder you open Claude Code in. On Windows, write the full paths yourself, for example `C:\path\to\dsa-coach-MCP\.venv\Scripts\python.exe C:\path\to\dsa-coach-MCP\server.py`.

Then check the connection:

```bash
claude mcp list
```

The list should include `dsa-coach: ... ✔ Connected`.

### 6. Restart Claude Code

Close any open Claude Code session and start a new one with `claude`. Claude Code only loads MCP servers when it starts. Type `/mcp` inside it to see `dsa-coach` and its three tools.

## Usage

Talk to Claude normally. You never call the tools yourself; Claude picks the right one from what you say.

| You say | What happens |
| --- | --- |
| "I solved Two Sum (LeetCode 1), it was good." | Claude logs the attempt and tells you the next review date. |
| "I did LeetCode 3 but it was hard. I forgot to shrink the window." | Logged with the mistake, so it shows up in your history later. |
| "I finished Climbing Stairs." | Claude asks how it went before logging it. It never guesses a rating. |
| "What should I review today?" | The problems that are due or overdue, most overdue first. |
| "Show my sliding window attempts." / "What are my weak areas?" | Your past attempts, with their mistakes and lessons. |
| "Help me with LeetCode 15." | One small hint at a time. Ask for more, or for the full solution, when you want it. |

**Ratings:** `again` (couldn't solve it), `hard`, `good`, `easy`. Be honest: they decide when you see the problem next.

**Topics:** Arrays, Two Pointers, Sliding Window, Stack, Queue, Binary Search, Linked List, Trees, Tries, Heap / Priority Queue, Recursion, Backtracking, Graphs, Advanced Graphs, 1-d DP, 2-d DP, Greedy, Intervals, Math & Geometry, Bit Manipulation. You can say "DP" or "two pointers" in chat; Claude picks the matching topic.

**A good routine:** start each practice session with "what should I review today?", do those problems first, then new ones, and log every problem when you finish it.

## Your data

- Everything is saved in `coach.db`, a SQLite file created next to `coach.py` the first time Claude uses one of the tools. It never leaves your computer, and `.gitignore` keeps it out of git.
- To back it up, copy that file. To start over, delete it.
- Attempts are logged with today's date. There is no way yet to log a problem you solved on an earlier day.

## Updating and removing

Update to the latest version, then restart Claude Code:

```bash
cd dsa-coach-MCP
git pull
.venv/bin/pip install -r requirements.txt
```

Remove it from Claude Code:

```bash
claude mcp remove --scope user dsa-coach
```

Then delete the project folder. This also deletes your `coach.db`, so copy it first if you want to keep your history.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `python3 -m venv .venv` fails with "ensurepip is not available" | Install `python3-venv` (step 1). Then delete the half-made `.venv` folder and run step 3 again. |
| `pip install` says no matching version of `mcp` | Your Python is older than 3.11. Install a newer one and recreate `.venv` with it. |
| `claude mcp list` shows `dsa-coach` as failed | Usually a wrong path. Run `claude mcp get dsa-coach` to see the command it uses, then try that command yourself: it should start and wait silently (press Ctrl+C to stop it). Remove the server and add it again with the right paths. |
| Claude doesn't use the tools | Restart Claude Code after adding the server, and check `/mcp`. |
| Claude says a topic or rating was refused | It's not one of the allowed values above. Claude normally fixes it and tries again by itself. |
| You moved the project folder | The registered paths are now wrong. Remove the server and run step 5 again from the new folder. |

## Development

```bash
.venv/bin/python -m unittest -v                                       # all tests
.venv/bin/python -m unittest -v test_coach.TestSchedule.test_again_resets   # one test
```

- `coach.py` can be used on its own, without MCP. The tests cover the scheduling rules, replaying a history, and the topic and rating checks.
- After changing `server.py`, restart Claude Code to load the new version.
- Never `print` to stdout in `server.py`: Claude Code talks to the server over stdout, so a stray print breaks the connection. Print to `sys.stderr` instead.

## Tech

Python 3, SQLite (standard library `sqlite3`), and the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (v2). No other dependencies.

## Credits

The idea came from a [Reddit thread on r/leetcode](https://www.reddit.com/r/leetcode/s/rWVD8WdHva) where someone asked how to use Claude for spaced repetition while preparing for DSA interviews. One reply shared [interview-coach-MCP](https://github.com/SarthakS8528/interview-coach-MCP), an MCP server that stores LeetCode attempts and searches past mistakes with embeddings. This project is my own, smaller take on the same idea, built from scratch with a focus on spaced repetition. No code was copied from it.

The scheduling is based on the SM-2 algorithm by Piotr Woźniak.
