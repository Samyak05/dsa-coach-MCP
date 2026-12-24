# NOTES: everything to learn for DSA Coach

Read sections 1 to 4 first. Read section 5 before Phase 2 and section 6 before Phase 3. We add to this file as we build, so by the end it is your interview revision sheet.

## Contents

1. The big picture
2. Words you will see
3. The Python you need
4. Databases and SQL
5. Spaced repetition
6. MCP
7. Git
8. Interview questions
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

### My practice: Valid Parentheses

Worked out by hand on 24 December 2026. I tried it on 23 December and rated my attempts good, good, hard, good.

| Date | You said | Streak | Wait | Ease | Next date |
|---|---|---|---|---|---|
| 23 Dec | good | 1 | 1 | 2.5 | 24 Dec |
| 24 Dec | good | 2 | 6 | 2.5 | 30 Dec |
| 30 Dec | hard | 3 | 15 | 2.35 | 14 Jan |
| 14 Jan | good | 4 | 15 x 2.35 = 35.25, so 35 | 2.35 | 18 Feb |

- **Did "hard" change the wait that day?** No. It gives the same 15 days as "good", because the wait uses the ease from before the attempt.
- **My slip:** on my first try I wrote the ease in row 3 as 1.35 instead of 2.35. That moved the next review by about two weeks, and nothing warned me. This is why code calculates the dates and tests check them.

### Dates in Python

```python
from datetime import date, timedelta

start = date(2026, 12, 21)
print(start + timedelta(days=15))
```

It prints `2027-01-05`. Dates written as year-month-day also sort correctly as plain text, so SQLite can compare them.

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
| `log_attempt` | Saves one attempt and sets the next review date |
| `due_today` | Lists the problems to review now |
| `get_history` | Returns past attempts, for all topics or one |

*Added in Phase 3: the real server code, how to connect it, and the problems we hit.*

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

Don't memorise these answers. Say them out loud in your own words.

**What does your project do?**
It remembers my LeetCode attempts, schedules reviews with spaced repetition, and lets Claude use that history to coach me. *(Say this only once Phase 3 is done.)*

**Where did the idea come from?**
A Reddit thread where people shared similar tools. One stored attempts for Claude but had no review schedule. Another had a schedule but didn't keep past ratings. I combined the two ideas and wrote my own version.

**Why SQLite?**
There is one user and the data is small. It is a single file with nothing to install. If many people used it at once, I would consider a database like PostgreSQL.

**Why not let Claude calculate the review dates?**
Dates must be exact and the same every time. Ordinary code does that, and I can test it. A language model can make arithmetic mistakes.

**Why not just use Claude's built-in memory?**
I need complete, structured records that I can search and calculate with, and I want to own the data.

**What is SQL injection, and how do you avoid it?**
It is when input is run as a database command. I pass values using `?` placeholders, so they are always treated as data.

**What is MCP, and why use it?**
It is a standard way to connect AI apps to other programs. I write one server, and any app that supports MCP can use it.

**Why didn't you use embeddings or a vector database?**
A few hundred short notes don't need one. I would add it only if normal search was missing useful results.

**To answer as we build:**

- How did you test the schedule? *(Phase 2)*
- What happens if someone logs a bad rating? *(Phase 1)*
- How does Claude decide which tool to call? *(Phase 3)*
- What was the hardest bug? *(Phase 4)*
- What would you change if 10,000 people used it? *(Phase 5)*

---

## 9. My own words

After each phase, write 2-3 sentences here without looking at the notes above. If you get stuck, that is the part to read again.

**Phase 0, what are we building and why?**

**Phase 1, how does an attempt get saved?**

**Phase 2, how is the next review date chosen?**

**Phase 3, what happens when I ask Claude a question?**

**Phase 4, what broke and how did I fix it?**

---

## 10. Where to read more

- [The Python tutorial](https://docs.python.org/3/tutorial/): chapters 3, 4 and 5 cover what we need
- [SQLBolt](https://sqlbolt.com/): short SQL lessons you do in the browser
- [Python's sqlite3 guide](https://docs.python.org/3/library/sqlite3.html): just the tutorial at the top
- [The MCP website](https://modelcontextprotocol.io/): leave this until Phase 3
