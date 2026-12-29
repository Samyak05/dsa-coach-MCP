# NOTES: everything to learn for DSA Coach

Read sections 1 to 4 first. Read section 5 before Phase 2 and section 6 before Phase 3. We add to this file as we build. Interview questions and answers, including the problems we hit, are in `INTERVIEW_NOTES.md`.

## Contents

1. The big picture
2. Words you will see
3. The Python you need
4. Databases and SQL
5. Spaced repetition
6. MCP
7. Git
8. Interview questions (moved)
9. My own words
10. Where to read more

---

## 1. The big picture

You practise LeetCode with Claude. Two things go wrong:

1. **You forget.** A problem you solved in June feels new in August.
2. **Claude has no proper record.** It can't reliably list every mistake you made last month.

We fix both with one program. It saves every attempt, works out when you should see each problem again, and lets Claude use that information.

**Who does what:**

| Part | Good at | So it does |
|---|---|---|
| Claude | Understanding language, coaching | Turns "I messed up the base case" into tidy data, gives hints, spots patterns |
| Your code | Exact, repeatable work | Saves data, calculates dates |

This split is the main design idea in the project. Dates must be right every time, so ordinary code calculates them, not an AI model.

---

## 2. Words you will see

| Word | Meaning |
|---|---|
| **Function** | A named piece of code that takes inputs and returns a result |
| **Library** | Code someone else wrote that you can use |
| **Standard library** | Libraries that come with Python, so there is nothing to install |
| **Database** | A program or file that stores data so you can search it |
| **Table** | Like one sheet in a spreadsheet: columns and rows |
| **Row** | One record, such as one attempt |
| **SQL** | The language used to ask a database questions |
| **LLM** | Large language model, the kind of AI that Claude is |
| **Server** | A program that waits for requests and answers them |
| **MCP** | Model Context Protocol, a standard way to connect AI apps to other programs |
| **Tool** | A function that Claude is allowed to call |
| **Test** | Code that checks whether your other code is right |
| **Pure function** | A function that only uses its inputs and returns a result, without touching a database, a file or the screen |

---

## 3. The Python you need

You need four things: lists, dictionaries, loops and functions. This example uses all of them.

```python
books = [
    {"title": "Dune", "pages": 412},
    {"title": "Emma", "pages": 320},
    {"title": "Ulysses", "pages": 730},
]


def long_books(items, minimum):
    result = []
    for item in items:
        if item["pages"] >= minimum:
            result.append(item["title"])
    return result


print(long_books(books, 400))
```

It prints `['Dune', 'Ulysses']`.

- `[ ]` is a **list**: many things in order.
- `{ }` is a **dictionary**: values with names. `item["pages"]` gets the value named `pages`.
- `for item in items` repeats the indented lines once per item.
- `def` creates a function, and `return` hands back the answer.

**Indentation matters.** The spaces at the start of a line decide what is inside the loop or the `if`. One of the Reddit projects seems to have a bug caused by exactly this: its `return` sits inside a loop.

**Check yourself:** what would it print if you moved `return result` four spaces to the right? Guess, then try it.

### More Python, learnt in Phase 1

**Default values.** A parameter with `=` after it is optional:

```python
def add_book(title, pages, note=None):
    return (title, pages, note)


print(add_book("Dune", 412))
print(add_book("Dune", 412, "great"))
```

It prints `('Dune', 412, None)`, then `('Dune', 412, 'great')`. `None` is Python's word for "nothing here".

**Stopping with an error: `raise`.** `raise` stops the function there, so nothing below it runs. `try` and `except` catch the error, so the program carries on:

```python
def add_book(title, pages):
    if pages < 1:
        raise ValueError(f"pages must be at least 1, got {pages}")
    return title


try:
    add_book("Dune", -5)
except ValueError as error:
    print("refused:", error)
print("still running")
```

It prints `refused: pages must be at least 1, got -5`, then `still running`. Without `try`, the program would stop at the error.

**Cleaning text.** `.strip()` removes spaces from both ends, and `.lower()` turns capitals into small letters:

```python
print("  Good ".strip().lower())
```

It prints `good`.

**`if __name__ == "__main__":`.** Importing a file runs every line in it. Python sets `__name__` to `"__main__"` when you run a file directly, and to the file's name (such as `"coach"`) when another file imports it. So lines under this `if` run only when you run the file yourself. Put test code there, so it doesn't run when the server imports the file.

### More Python, learnt in Phase 2

These examples use your own `coach.py`.

**Returning several values.** `schedule` returns three values at once, and you can catch them in three names. A `*` in a call spreads a group of values out into separate inputs:

```python
from coach import schedule

streak, wait, ease = schedule(2, 6, 2.5, "hard")
print(streak, wait, ease)

state = (2, 6, 2.5)
print(schedule(*state, "good"))
```

It prints `3 7 2.35`, then `(3, 15, 2.5)`. The same idea works in a loop: `for attempted_on, rating in history:` takes each pair apart.

**Decimals are not exact.** Computers store decimals in binary, so small errors appear and build up:

```python
print(0.1 + 0.2)
print(2.5 - 0.15 - 0.15 - 0.15)
print(round(2.5 - 0.15 - 0.15 - 0.15, 2))
print(round(12.5), round(13.5))
```

It prints `0.30000000000000004`, `2.0500000000000003`, `2.05`, then `12 14`. That's why `schedule` rounds the ease to 2 places and the wait to whole days. The last line shows that a number exactly halfway goes to the even neighbour.

**Pure functions.** `schedule` and `replay` only use their inputs and only return a result: no database, no printing. The same inputs always give the same answer, so they're easy to test.

**A default value is worked out once,** when Python reads the `def` line, not on every call. So a default that must be fresh each time starts as `None`:

```python
def due_today(today=None):
    if today is None:
        today = date.today()
```

With `today=date.today()` in the `def` line, a server running for a week would still think it's the day it started.

**Sorting by one part of each item.** `due` holds pairs of problem number and date:

```python
from datetime import date

due = [(70, date(2029, 1, 4)), (187, date(2028, 8, 10))]
due.sort()
print(due)
due.sort(key=lambda pair: pair[1])
print(due)
```

The first sort compares the first item, the number, so 70 stays first. The second compares `pair[1]`, the date, so 187 (August 2028) comes first. `lambda pair: pair[1]` is a one-line function with no name: give it a pair, and it returns the date.

### Testing with `unittest`

A test states the answer you expect, and Python checks it for you. This is part of your `test_coach.py`:

```python
import unittest
from coach import schedule


class TestSchedule(unittest.TestCase):
    def test_again_resets(self):
        self.assertEqual(schedule(3, 16, 2.5, "again"), (0, 1, 2.3))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            schedule(3, 16, 2.5, "banana")


if __name__ == "__main__":
    unittest.main()
```

- Each test is a method whose name starts with `test_`, inside a class based on `unittest.TestCase`.
- `assertEqual(actual, expected)` fails if the two differ. `with self.assertRaises(ValueError):` fails if the code inside does *not* raise that error.
- Run every test with `python3 -m unittest -v`, or one with `python3 -m unittest -v test_coach.TestSchedule.test_again_resets`.

A failing test shows both values. Expecting the old "hard" rule gives:

```
AssertionError: Tuples differ: (3, 7, 2.35) != (3, 15, 2.35)
```

Two rules:

1. **Work out the expected value by hand.** If you copy what the code prints, the test passes even when the code is wrong.
2. **A test must be able to fail.** Ask what it would show if the code were broken. `[]` from `due_today` proved nothing until it could be asked about a day when something was due.

---

## 4. Databases and SQL

### Why a database and not a text file?

You could save attempts in a text or CSV file. A database gives you:

- **Questions:** "show every DP problem I rated hard" is one line.
- **Safety:** a save either fully happens or doesn't happen at all.
- **Rules:** you can insist that every attempt has a title.

### Why SQLite?

Most databases are separate programs that you install and keep running. SQLite is one file on your disk, and Python supports it out of the box. That suits an app with one user.

### The four commands

| SQL | What it does |
|---|---|
| `CREATE TABLE` | Makes a table |
| `INSERT` | Adds a row |
| `SELECT` | Reads rows |
| `WHERE` | Keeps only the rows that match; it is added to a `SELECT` |

### Complete example

```python
import sqlite3

db = sqlite3.connect("books.db")

db.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        pages INTEGER
    )
""")

db.execute("INSERT INTO books (title, pages) VALUES (?, ?)", ("Dune", 412))
db.commit()

for row in db.execute("SELECT id, title, pages FROM books WHERE pages > ?", (400,)):
    print(row)

db.close()
```

The first run prints `(1, 'Dune', 412)`. Every later run adds one more row.

- `connect` opens the file, or creates it if it is missing.
- `IF NOT EXISTS` lets you run the program again without an error.
- `PRIMARY KEY` gives each row its own number.
- `NOT NULL` means the value can't be missing.
- `commit` makes the save permanent. Forget it and your new row is lost.
- `(400,)` needs the comma, because that is how Python writes a tuple with one item.

### Why the `?` marks?

Never build SQL by gluing text together:

```python
# WRONG
db.execute(f"INSERT INTO books (title) VALUES ('{title}')")
```

A title like `Ender's Game` breaks this, because its `'` ends the text early. Worse, someone could type SQL commands as the title and the database might run them. That attack is called **SQL injection**. With `?`, the database always treats the value as plain data.

### More SQL, learnt in Phase 1

**Ignoring capital letters: `COLLATE NOCASE`.** Put it on a column, and every comparison on that column ignores capitals, including when you count rows by topic:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE books (title TEXT NOT NULL COLLATE NOCASE)")
db.execute("INSERT INTO books (title) VALUES (?)", ("Dune",))
print(db.execute("SELECT title FROM books WHERE title = ?", ("DUNE",)).fetchall())
db.close()
```

It prints `[('Dune',)]`. `":memory:"` makes a database that exists only while the program runs, which is handy for experiments.

**Changing a table.** `CREATE TABLE IF NOT EXISTS` does nothing when the table already exists, so adding a column or rule to it changes nothing. While the data is made up, delete the `.db` file and let the program create it again.

**Errors you have seen:**

| Error | Meaning |
|---|---|
| `NOT NULL constraint failed: attempts.title` | A required value was missing |
| `Incorrect number of bindings supplied` | The number of `?` marks and values differ, often because of a missing comma in `(value,)` |
| `Cannot operate on a closed database` | The connection was used after `close()` |

**A trap with `with`.** `with sqlite3.connect("x.db") as db:` commits for you at the end of the block, but it does **not** close the connection. You still need `db.close()`.

### More SQL, learnt in Phase 2

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE attempts (id INTEGER PRIMARY KEY, attempted_on TEXT, problem_number INTEGER, rating TEXT)")
db.executemany("INSERT INTO attempts (attempted_on, problem_number, rating) VALUES (?, ?, ?)", [
    ("2026-12-24", 70, "good"),
    ("2026-12-24", 20, "good"),
    ("2026-12-25", 70, "again"),
])
print(db.execute("SELECT DISTINCT problem_number FROM attempts").fetchall())
print(db.execute("SELECT attempted_on, rating FROM attempts WHERE problem_number = ? ORDER BY attempted_on, id", (70,)).fetchall())
db.close()
```

It prints `[(70,), (20,)]`, then `[('2026-12-24', 'good'), ('2026-12-25', 'again')]`.

- **`SELECT DISTINCT`** gives each value once, even though 70 appears twice.
- **Each row is a tuple, even with one column:** `(70,)`, not `70`. Use `row[0]` to get the number.
- **Name the columns you need** instead of `*`, so each row holds only those, in that order.
- **`ORDER BY` with two columns:** sort by the first, and use the second only when the first is equal. Without an `ORDER BY`, SQLite promises no order at all, and it promises none among rows that tie.

---

## 5. Spaced repetition

### The idea, without maths

Memories fade, but each time you recall something just as it is fading, it fades more slowly the next time. So:

- **Review every problem every day:** you remember them, but 150 problems would take all day.
- **Never review:** you forget.
- **Spaced repetition:** review each problem just before you would forget it, so waits get longer every time you succeed.

Think of watering plants. Some need water every day, a cactus once a month. Your program learns which problem is which plant: problems you find hard come back often, easy ones rarely. Your time goes where you are weak.

### The three numbers for each problem

| Number | Meaning | Starts at |
|---|---|---|
| **Streak** | How many times in a row you solved it | 0 |
| **Wait** | How many days until you see it again | 0 |
| **Ease** | How easy this problem is *for you*. Bigger means waits grow faster | 2.5 |

Why both wait and ease? **Wait** answers "when do I see this next?" **Ease** remembers what kind of problem it is for you, over many reviews. That is the cactus or daily-plant label.

### The recipe

After you try a problem, you rate it: again (couldn't solve it), hard, good or easy. Then:

1. **If you said "again":** streak goes back to 0, wait becomes 1 day, ease goes down by 0.20.
2. **Otherwise,** streak goes up by 1, then work out the new wait:
   - streak 1: wait 1 day
   - streak 2: wait 6 days
   - streak 3 or more: new wait = old wait x ease, rounded
   - **Our change (chosen in Phase 2):** from streak 3, "hard" gives old wait x 1.2 instead, as Anki does. See "Something to think about" below.
3. **Then change the ease:** hard takes away 0.15, good leaves it, easy adds 0.15.
4. **Ease never goes below 1.3.**
5. **Next review date** = today + wait.

### Two problems, side by side

Both start on 23 December with ease 2.5.

**Coin Change, which you find hard:**

| Date | You said | Streak | Wait | Ease | See it again |
|---|---|---|---|---|---|
| 23 Dec | again | 0 | 1 | 2.30 | 24 Dec |
| 24 Dec | hard | 1 | 1 | 2.15 | 25 Dec |
| 25 Dec | good | 2 | 6 | 2.15 | 31 Dec |
| 31 Dec | good | 3 | 6 x 2.15 = 12.9, so 13 | 2.15 | 13 Jan |
| 13 Jan | again | 0 | 1 | 1.95 | 14 Jan |

**Two Sum, which you find easy:**

| Date | You said | Streak | Wait | Ease | See it again |
|---|---|---|---|---|---|
| 23 Dec | easy | 1 | 1 | 2.65 | 24 Dec |
| 24 Dec | easy | 2 | 6 | 2.80 | 30 Dec |
| 30 Dec | easy | 3 | 6 x 2.80 = 16.8, so 17 | 2.95 | 16 Jan |
| 16 Jan | good | 4 | 17 x 2.95 = 50.15, so 50 | 2.95 | 7 Mar |

By mid-January, Two Sum is pushed to March, while Coin Change keeps coming back.

### Why these rules?

- **Why fixed waits of 1 and 6 days at the start?** A new memory is fragile, so the first reviews must be close together. Multiplying from 1 day would also grow too slowly (1 x 2.5 = 2.5 days). The creator of SM-2 chose these numbers from experience.
- **Why does "again" reset the wait but keep the ease?** You forgot, so you start the climb again. The lower ease remembers that this problem is hard for you, so the climb is slower next time.
- **Why the 1.3 floor?** Without it, ten "hard" ratings would push ease close to 1. Then the wait would stop growing (13 x 1 = 13 days, forever) and the problem would never leave your list.

### Rate honestly

With LeetCode you can remember the *answer* without being able to *solve* the problem. If you only recognised the solution, or needed a hint, say "again" or "hard". Rating it higher hides a weak spot from the schedule.

### The name: SM-2

The method is called SM-2. It was made for the SuperMemo program, and Anki's older scheduler is based on it. Ours is a simplified version.

### Something to think about

In this recipe, the ease changes *after* the new wait is worked out. So on the day you say "hard", you get the same wait as if you had said "good". The rating only shows up from the review after that. You will choose your own rule in Phase 2, and having a reason for it is a good interview answer.

**What I chose:** from streak 3, "hard" multiplies the wait by 1.2 instead of by the ease, so "hard" brings the problem back sooner on the same day I say it. Anki does the same.

### My practice: Valid Parentheses

Worked out by hand on 24 December 2026. I tried it on 23 December and rated my attempts good, good, hard, good.

| Date | You said | Streak | Wait | Ease | Next date |
|---|---|---|---|---|---|
| 23 Dec | good | 1 | 1 | 2.5 | 24 Dec |
| 24 Dec | good | 2 | 6 | 2.5 | 30 Dec |
| 30 Dec | hard | 3 | 15 | 2.35 | 14 Jan |
| 14 Jan | good | 4 | 15 x 2.35 = 35.25, so 35 | 2.35 | 18 Feb |

- **Did "hard" change the wait that day?** Not with this recipe. It gives the same 15 days as "good", because the wait uses the ease from before the attempt.

**After the rule change (hard x 1.2), rows 3 and 4 become:**

| Date | You said | Streak | Wait | Ease | Next date |
|---|---|---|---|---|---|
| 30 Dec | hard | 3 | 6 x 1.2 = 7.2, so 7 | 2.35 | 6 Jan |
| 6 Jan | good | 4 | 7 x 2.35 = 16.45, so 16 | 2.35 | 22 Jan |

Now "hard" gives 7 days instead of 15. These are the values `test_coach.py` checks.

- **My slip:** on my first try I wrote the ease in row 3 as 1.35 instead of 2.35. That moved the next review by about two weeks, and nothing warned me. This is why code calculates the dates and tests check them.

### Dates in Python

```python
from datetime import date, timedelta

start = date(2026, 12, 21)
print(start + timedelta(days=15))
```

It prints `2027-01-05`. Dates written as year-month-day also sort correctly as plain text, so SQLite can compare them.

The database stores dates as text, so turn them back into dates before doing maths. Dates compare like numbers:

```python
from datetime import date, timedelta

last = date.fromisoformat("2026-12-24")
print(last + timedelta(days=16))
print(date(2028, 8, 10) <= date(2029, 1, 4))
```

It prints `2027-01-09`, then `True`.

### How our code uses the recipe

Nothing about the schedule is saved. Each time it's needed, the code replays the ratings:

```
due_today()                  for every problem: is its next date on or before today?
  └─ review_state(70)        reads problem 70's attempts, oldest first
       └─ replay(history)    starts at 0, 0, 2.5 and calls schedule once per attempt
            └─ schedule()    applies one rating
```

- **Why replay instead of saving the dates?** The attempts are the only record, so nothing can disagree with them, and a rule change (like the ×1.2 for "hard") updates every date by itself.
- **Order of the due list:** most overdue first. The ease already decides how often a problem returns, so sorting by ease would count difficulty twice. A problem you've never tried isn't in the database, so the list only holds reviews.

---

## 6. MCP

### The problem it solves

Claude can write text, but it can't open your `coach.db` unless something connects the two. Before MCP, each AI app needed its own custom connection to each service. MCP is one shared standard, a bit like USB: build one server, and any app that supports MCP can use it.

### The three roles

| Role | In our project |
|---|---|
| **Host**: the app you talk to | Claude Code |
| **Client**: the part inside the host that handles the connection | Built into Claude Code |
| **Server**: the program that offers tools | Your `server.py` |

### What happens when you ask "what should I review today?"

1. When it connects, Claude Code asks your server which tools it has.
2. Claude reads your question and the tool descriptions, and picks `due_today`.
3. Claude Code calls `due_today` on your server.
4. Your function reads `coach.db` and returns a list.
5. Claude turns that list into a friendly answer.

Claude never touches the database. It can only call the tools you offer, which keeps you in control.

### Our three tools

| Tool | What it does |
|---|---|
| `log_attempt` | Saves one attempt and returns its next review date, worked out from the attempts |
| `due_today` | Lists the problems to review now |
| `get_history` | Returns past attempts, for all topics or one |

### The real server, in your `server.py`

```python
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
import coach

mcp = MCPServer("dsa-coach", instructions="""- When I'm working on a problem, give hints one at a time...""")


@mcp.tool()
def due_today() -> list[dict]:
    """Return the coding problems due for review today or overdue, most overdue first.

    Call this when the user asks what to practise or review today."""
    results = []
    for problem_number, next_date in coach.due_today():
        results.append({"problem_number": problem_number, "next_date": next_date})
    return results


if __name__ == "__main__":
    mcp.run()
```

| Part | What it does |
|---|---|
| `MCPServer("dsa-coach", instructions=...)` | Creates the server. `instructions` is sent to Claude whenever the server is connected: the coaching rules live here |
| `@mcp.tool()` | A **decorator**: a line starting with `@` that hands the function below it to something else. Here it registers the function as a tool. The tool's name is the function's name |
| The docstring | Becomes the tool's description. Claude decides *when* to call a tool from this text alone |
| Type hints (`topic: str \| None = None`) | Become the input rules. Wrong types are refused before your code runs, and `= None` makes an input optional |
| Returning dictionaries | Each value reaches Claude with a name. A plain tuple arrives as loose values. Dates are turned into text by the library |
| `mcp.run()` | Starts the server on **stdio**: it reads requests from its input and writes answers to its output |

**Version 2 renamed things.** Older tutorials use `from mcp.server.fastmcp import FastMCP`, which fails with `ModuleNotFoundError` in version 2.

### Errors that reach Claude

The library hides the text of ordinary errors. A `ValueError` reaches Claude only as "Error executing tool log_attempt". To pass the message on, catch it and raise the library's `ToolError`:

```python
try:
    coach.save_attempt(problem_number, title, topic, rating, mistake, lesson)
except ValueError as error:
    raise ToolError(str(error))
```

Claude then sees "rating must be one of ('again', 'hard', 'good', 'easy'), got 'banana'" and can fix its call.

### Never `print` in the server

The server's output *is* the message channel. A `print` puts text on it that isn't a message, and the client reports `Failed to parse JSONRPC message`. For debug output use `print("...", file=sys.stderr)`. `print` in `coach.py` is safe only under `if __name__ == "__main__":`.

### Setting it up

```bash
sudo apt install python3-venv           # once per machine, on Debian
python3 -m venv .venv                   # a private Python for this project
source .venv/bin/activate               # in every new terminal
python -m pip install -r requirements.txt
claude mcp add dsa-coach -- /full/path/.venv/bin/python /full/path/server.py
```

- **Virtual environment:** Debian blocks installing libraries into the system Python, so the project gets its own copy in `.venv/`. It stays out of git; `requirements.txt` (`mcp>=2,<3`) rebuilds it.
- **Absolute paths and the venv's Python,** because Claude Code starts the server itself, maybe from another folder, and only the venv has the `mcp` library.
- **Restart Claude Code after changing `server.py`.** The server is started once per session.

### Finding the database from any folder

`sqlite3.connect("coach.db")` looks in the folder the program was *started from*, and quietly creates an empty database if there's none. So `coach.py` builds the path from its own location:

```python
from pathlib import Path

DB_PATH = Path(__file__).parent / "coach.db"
print(Path("/home/me/dsa-coach-MCP/coach.py").parent / "coach.db")
```

The `print` line shows how it works and prints `/home/me/dsa-coach-MCP/coach.db`. `__file__` is the path of the current file, `.parent` is its folder, and `/` joins paths.

---

## 7. Git

Git saves snapshots of your project, so you can go back when something breaks. GitHub is a website that stores those snapshots and lets others see them.

| Command | What it does |
|---|---|
| `git init` | Starts tracking this folder |
| `git status` | Shows what has changed |
| `git add coach.py` | Chooses a file for the next snapshot |
| `git commit -m "Save attempts to SQLite"` | Takes the snapshot |

A file called `.gitignore` lists what git should skip. Ours will include `coach.db`, because your practice history is personal.

---

## 8. Interview questions

These are now in `INTERVIEW_NOTES.md`, organised by phase and step, together with the problems we hit and how we fixed them.

---

## 9. My own words

After each phase, write 2-3 sentences here without looking at the notes above. If you get stuck, that is the part to read again.

**Phase 0, what are we building and why?**

I'm building a program that remembers every LeetCode attempt I make: how I rated it, what went wrong and what I learned. It uses spaced repetition to choose which problems I review each day, so the ones I find hard come back often and the easy ones rarely. Claude connects to it through MCP, so I can log attempts and ask what to review just by chatting, while my code does the exact work of saving data and calculating dates.

**Phase 1, how does an attempt get saved?**

In Phase 1, I built the storage layer for my DSA coach in Python with SQLite, using one function to save attempts and another to fetch all of them or just one topic's. When save_attempt is called, it removes extra spaces from the topic, converts the rating to lowercase, and rejects any rating that isn't again, hard, good or easy, with a clear message so that Claude can fix its own mistake when it calls the function. It then connects to coach.db (creating the table if needed), inserts the attempt with today's date, commits the change and closes the connection. Capital letters in topics are handled by the database itself, through COLLATE NOCASE, so "dp" and "DP" count as the same topic.

**Phase 2, how is the next review date chosen?**

Nothing about the schedule is saved. Each time I need a problem's state, the coach replays all its past attempts, oldest first, through schedule(), which updates the streak, wait and ease after each rating. "again" resets the wait to 1 day and lowers the ease. Successes wait 1 day, then 6, then the previous wait times the ease, or times 1.2 for "hard". The next review date is the last attempt's date plus the final wait, and due_today() lists the problems due today or earlier, most overdue first.

**Phase 3, what happens when I ask Claude a question?**

In Phase 3, I turned my DSA coach into an MCP server so that Claude can use it directly. I exposed three tools: due_today lists problems to review, get_history returns past attempts with their mistakes and lessons, and log_attempt saves a new attempt and returns its next review date. Each tool is a thin wrapper around coach.py, using type hints to describe its inputs and a docstring to tell Claude when to call it. When I ask something like "what should I review today?", Claude reads the tool descriptions, picks due_today, Claude Code sends the call to my server over stdio, and my code reads coach.db and returns the answer, which Claude turns into a reply. If coach.py refuses an input, such as an unknown rating or topic, server.py turns the ValueError into a ToolError, so Claude sees the reason and can retry. Finally, I added coaching rules through the server's instructions, such as giving hints one at a time and not revealing solutions unless I ask.

**Phase 4, what broke and how did I fix it?**

---

## 10. Where to read more

- [The Python tutorial](https://docs.python.org/3/tutorial/): chapters 3, 4 and 5 cover what we need
- [SQLBolt](https://sqlbolt.com/): short SQL lessons you do in the browser
- [Python's sqlite3 guide](https://docs.python.org/3/library/sqlite3.html): just the tutorial at the top
- [The MCP website](https://modelcontextprotocol.io/): leave this until Phase 3
