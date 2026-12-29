# DSA Coach interview notes

Questions an interviewer may ask, with short answers to say out loud. `NOTES.md` explains how things work in more depth. Each step adds its questions here, including the problems we hit and how we fixed them. At the end this becomes the revision sheet.

Don't memorise the answers. Say them in your own words.

---

## The whole project

**1. What does your project do?**
It remembers my LeetCode attempts, schedules reviews with spaced repetition, and lets Claude use that history to coach me. *(Say this only once Phase 3 is done.)*

**2. Where did the idea come from?**
A Reddit thread where people shared similar tools. One stored attempts for Claude but had no review schedule. Another had a schedule but didn't keep past ratings. I combined the two ideas and wrote my own version.

**3. Why not let Claude calculate the review dates?**
Dates must be exact and the same every time. Ordinary code does that, and I can test it. A language model can make arithmetic mistakes. So can people: when I worked out a schedule by hand, I wrote 2.5 - 0.15 as 1.35, which moved a review by about two weeks, and nothing warned me.

**4. Why not just use Claude's built-in memory?**
I need complete, structured records that I can search and calculate with, and I want to own the data.

**5. What is MCP, and why use it?**
It is a standard way to connect AI apps to other programs. I write one server, and any app that supports MCP can use it.

**6. Why didn't you use embeddings or a vector database?**
A few hundred short notes don't need one. I would add it only if normal search was missing useful results.

---

## Phase 0 · Understand and set up

**What it does:** no code yet. We chose the idea, studied two similar projects and learnt how spaced repetition works.

**1. How does spaced repetition decide when to review a problem?**
Each problem keeps a streak, a wait and an ease. If I fail, the wait goes back to 1 day. If I succeed, it becomes 1 day, then 6, then the last wait times the ease. "Hard" lowers the ease and "easy" raises it, so problems I find hard come back more often.

**2. In your schedule, does rating "hard" shorten the next wait?**
In plain SM-2, no: the wait uses the ease from before the attempt, so "hard" only slows down the waits after that. I found this when I worked a schedule out by hand, so I changed it the way Anki does: from the third success on, "hard" multiplies the wait by 1.2 instead of by the ease. In my example, a "hard" on 30 December brings the problem back after 7 days instead of 15. The point of the app is to bring back problems I struggled with sooner.

**3. Why is there a lower limit of 1.3 on ease?**
Without it, many "hard" ratings would push ease close to 1. Then the wait would stop growing, and the problem would never leave my list.

---

## Phase 1 · Save attempts

**Summary:** `coach.py` saves each attempt to SQLite and reads them back, for every topic or just one. It refuses incomplete attempts and unknown ratings, and accepts any capitals and spaces.

### Step 1 · Designing the `attempts` table

**What it does:** decides what is stored about each attempt. There is one row per attempt, and old rows are never overwritten.

**1. Walk me through your table.**
`id`, `attempted_on`, `problem_number`, `title`, `topic` and `rating`, plus two optional columns, `mistake` and `lesson`. I never overwrite a row, so I can see whether I'm improving.

**2. Why SQLite?**
There is one user and the data is small. It is a single file with nothing to install. If many people used it at once, I would consider a database like PostgreSQL.

**3. Why identify a problem by its LeetCode number and not its title?**
A typed title can be spelled two ways, such as "Two Sum" and "two sum". Then one problem looks like two, and its schedule splits. The number never changes, so I keep the title only for display.

**4. How do you store dates in SQLite?**
As text in year-month-day form, like `2026-12-24`. SQLite has no real date type: when I tested a `DATE` column, it accepted "next tuesday" and turned `20261224` into a number. Year-month-day text also sorts in date order, so comparing dates still works.

**5. What problems did you hit while designing the table, and how did you fix them?**
- **A space in a column name.** My first draft had `leetcode question TEXT`. SQLite gave no error: it made a column called `leetcode` with the type "question TEXT". The `/` in `notes/learning` did cause an error. Fix: lowercase names joined by underscores, like `problem_number`.
- **The `DATE` type.** It looked right but accepted anything. Fix: use `TEXT`, and always let Python write the date with `date.today().isoformat()`.

Lesson: SQLite accepts a lot without complaining, so I test what it actually stored.

**6. How do you keep topics consistent?**
Each topic always has one spelling, for example "DP" and never "Dynamic Programming". Otherwise one topic splits into two, the same problem as with titles. If that goes wrong in real use, the fix is a fixed list of allowed topics.

**7. Why separate `mistake` and `lesson` columns?**
"What do I keep getting wrong?" only needs to read the mistakes. Both are optional, because an easy solve may have no mistake.

**8. Why no time taken, difficulty or confidence score?**
The schedule doesn't need them, and the rating already says how the attempt went. I'd add one only if real use showed that I missed it.

### Step 2 · Saving and reading attempts in `coach.py`

**What it does so far:** `save_attempt()` saves one attempt with today's date, and `get_attempts()` returns them all, or only one topic's with `get_attempts("DP")`. Each opens its own connection through a `connect()` helper that also creates the table if it is missing.

**1. What is SQL injection, and how do you avoid it?**
It is when input is run as a database command. I pass values using `?` placeholders, so they are always treated as data.

**2. What does `commit` do, and what happens if you forget it?**
It makes the changes permanent. Without it, my program could see its new row while it ran, but nothing was saved: each run showed one row with id 1, and the database file held 0 rows.

**3. What problems did you hit, and how did you fix them?**
- **Forgot `commit`.** I found it by running the program twice: the second run should have shown two rows. Fix: `db.commit()` after the insert.
- **Empty attempts were accepted.** A row with every column empty went in without an error. Fix: `NOT NULL` on the five required columns.
- **The date was `"24 Dec"`.** That doesn't sort as a date. Fix: Python writes it with `date.today().isoformat()`, like `2026-12-24`.
- **One shared connection, closed at the end.** Any call after `db.close()` failed with "Cannot operate on a closed database". Fix: each function opens and closes its own connection.
- **Test code ran on import.** When another file imported `coach.py`, the import saved a made-up attempt and closed the connection, so that file's first call failed. It showed up in a test with a small file that imports `coach.py`, as the server will. Fix: put the test lines under `if __name__ == "__main__":`.
- **A missing comma in `(topic,)`.** I wrote `(topic)`, which is just the text, not a tuple. SQLite treated each letter as a separate value: "DP" gave "2 supplied" and "Sliding Window" gave 14. A one-letter topic would have worked by luck. Fix: `(topic,)`.
- **`get_attempts("dp")` found nothing.** SQLite compares text exactly, so "dp" didn't match "DP". Fix: `COLLATE NOCASE` on the `topic` column.
- **The test code stopped at the first error.** The "banana" test raised a `ValueError`, so the `print` lines after it never ran. Fix: `try` and `except ValueError`, so the program reports the error and carries on.
- **Spaces were stripped when saving but not when searching.** " Linked List " found nothing. Fix: strip the topic in `get_attempts` too.

**4. You added `NOT NULL`, but the old table didn't change. Why?**
`CREATE TABLE IF NOT EXISTS` does nothing when the table already exists. My data was made up, so I deleted `coach.db` and let the program create it again. With real data I'd keep, I would change the table with a migration, such as `ALTER TABLE`.

**5. Why does each function open its own connection?**
So it works whenever it is called. With one connection opened at the top and closed at the bottom, any later call failed. Opening SQLite only opens a file, so it is cheap. A small `connect()` helper creates the table if it's missing, so that setup isn't written twice.

**6. What does `if __name__ == "__main__":` do?**
Python sets `__name__` to `"__main__"` when you run a file directly, and to the module's name, here `"coach"`, when another file imports it. So code under that line runs only when I run the file myself, not when the server imports it.

**7. Why not `with sqlite3.connect(...) as db:`?**
For `sqlite3`, the `with` block commits or rolls back for you, but it does not close the connection. You still need `db.close()`.

**8. What happens if someone saves an attempt without a title?**
SQLite refuses it with `NOT NULL constraint failed: attempts.title`, and nothing is saved.

**9. How do you make the topic search ignore capital letters? Why on the column and not in the query?**
`COLLATE NOCASE` on the `topic` column, so "dp", "Dp" and "DP" all match. In the query it would fix only that one search. On the column it applies everywhere: when I later count attempts per topic, "DP" and "dp" count as one topic, not two. It covers capital letters only, so "Dynamic Programming" is still a different topic.

**10. What happens if someone logs a bad rating?**
`save_attempt` first removes spaces and capital letters, so "GOOD" and " good " are saved as "good". Anything that still isn't again, hard, good or easy stops with a `ValueError` that names the allowed values and the bad one, and nothing is saved. The meaning of "GOOD" is clear, so refusing it would only cause a pointless retry.

**11. Why check the rating in Python and not with a `CHECK` rule in the database?**
In Phase 3, Claude calls `save_attempt`, and the error message goes back to Claude so it can fix its mistake. My message is plain words and names the bad value; SQLite's lists the allowed values but not the bad one. The lowercase conversion has to happen in Python anyway. If other programs wrote to the database, I'd add a `CHECK` rule as a safety net.

**12. Where is the list of ratings kept?**
Once, in `RATINGS` at the top of `coach.py`. The check uses it now, and the schedule will use it in Phase 2, so the two can't drift apart.


---

## Phase 2 · Schedule reviews

**Summary:** `coach.py` works out when each problem is due by replaying its ratings through a simplified SM-2 schedule, and lists the due problems, most overdue first. Nothing about the schedule is saved. `test_coach.py` checks it with values worked out by hand.

### Step 1 · The `schedule` function

**What it does:** `schedule(streak, wait, ease, rating)` takes a problem's current state and a new rating, and returns the new streak, wait and ease. It doesn't touch the database.

**1. Why is the schedule a separate function that doesn't touch the database?**
Its result depends only on its inputs, which makes it a pure function. I can test it with plain numbers, without creating a database, and the same inputs always give the same answer.

**2. Why do you round the ease to 2 decimal places?**
Computers store decimals in binary, so numbers like 0.15 aren't stored exactly, and tiny errors build up. After three "hard" ratings the ease came out as `2.0500000000000003` instead of `2.05`. Rounding keeps it clean and makes exact comparisons in tests work. The classic example is `0.1 + 0.2`, which gives `0.30000000000000004`.

**3. How does Python round 12.5?**
To 12. When a number is exactly halfway, `round` picks the even neighbour, so `round(13.5)` is 14. This is called banker's rounding.

**4. What problems did you hit, and how did you fix them?**
- **The wait wasn't rounded.** "hard" gave `7.199999999999999` days, and the next multiplication built on that error, giving almost 17 instead of 16. Fix: `round()` the wait every time it is multiplied.
- **The ease drifted,** as in question 2. Fix: `round(ease, 2)` when returning it.
- **Bad ratings were scheduled silently.** "banana" was treated as "good", and so was " Hard " with spaces, which is a real rating giving the wrong result with no error. Fix: I moved the cleanup and check into one `clean_rating()` helper, used by both `save_attempt` and `schedule`, so the two can't disagree.
- **A test that printed nothing.** My "banana" test was in a `try`, so when no error was raised it printed nothing, and I almost missed it. Lesson: when a test prints nothing, check that it actually ran.

### Step 2 · Tests for `schedule`

**What it does:** `test_coach.py` uses Python's built-in `unittest` module. Six tests check `schedule`: a full sequence (good, good, hard, good), "again", "easy", the 1.3 ease floor, a bad rating, and a rating with spaces and capitals. Run them with `python3 -m unittest -v`.

**1. How did you test the schedule?**
With `unittest`. Each test calls `schedule` with fixed numbers and compares the result with values I worked out by hand, using `assertEqual`. For a bad rating, `assertRaises(ValueError)` checks that it is refused. Because `schedule` is a pure function, the tests need no database.

**2. Why work out the expected values by hand instead of copying what the code prints?**
If I copy the output, the test passes even when the code is wrong, so it only repeats the bug. A hand-worked answer is an independent check.

**3. How do you know your floor test really tests the floor?**
It starts from ease 1.4 and says "again", which takes away 0.20. Without the floor the result would be 1.2, so the test would fail. A test only proves something if it would fail when that thing is missing.

**4. What problems did you hit, and how did you fix them?**
- **The first test failed, and the test was wrong, not the code.** I took the expected values from my hand-worked table in the notes, but that table used the old rule, where "hard" multiplied by the ease (15 days, then 35). We had since changed it to x 1.2. Fix: I worked the values out again with the new rule (6 x 1.2 = 7.2, so 7, then 7 x 2.35 = 16.45, so 16) and updated the notes. Lesson: when a test fails, check the expected value as well as the code.

### Step 3 · Work out the schedule from the attempts

**What it does:** `review_state(problem_number)` reads that problem's attempts from the database, oldest first, and passes them to `replay(history)`. `replay` starts from streak 0, wait 0, ease 2.5, calls `schedule` once per attempt, and returns the streak, wait, ease and next review date. Nothing about the schedule is stored.

**1. Why recalculate the schedule every time instead of saving it?**
The attempts are the only record, so nothing can disagree with them. When I changed the "hard" rule, every date was updated automatically. Saved dates would have stayed wrong. Replaying a few dozen attempts takes microseconds. If it ever got slow, I'd add a table as a cache that can be rebuilt from the attempts.

**2. Why two functions, `replay` and `review_state`?**
So it can be tested without a database. `replay` is a pure function: it takes a list of (date, rating) pairs and returns the result, so I test it with plain values. `review_state` only fetches the rows. It's the same split as `schedule` and `save_attempt`.

**3. Why `ORDER BY attempted_on, id`?**
The order changes the result, so it must be the real order of the attempts. The date comes first, because an attempt might be logged later for an earlier day, and its `id` would then be out of order. The `id` breaks ties: two attempts on the same day have the same date, and SQLite doesn't promise any order among ties. Today `save_attempt` always uses today's date, so `id` alone would work, but sorting by date costs nothing and stays right.

**4. What does a problem you've never tried return?**
The starting state, `(0, 0, 2.5, None)`. The loop runs zero times, and `None` means there is no next date. It doesn't crash on an empty list.

**5. What problems did you hit, and how did you fix them?**
- **I got stuck writing it as one function** that reads the database, replays and works out the date. Fix: split it. I first turned my existing test loop into `replay`, then wrote `review_state` to call it.
- **One problem in my fake data was due in 742 days.** It had 12 attempts on the same day from running the script repeatedly, and each counted as a review. That's not a bug for real use, where I log one attempt per review, but the schedule doesn't check whether a review happened early.

### Step 4 · `due_today`

**What it does:** `due_today(today=None)` gets each problem number once with `SELECT DISTINCT`, calls `review_state` for each, and keeps the problems whose next date is on or before `today`. With no input, `today` is the real date.

**1. How do you check a function that depends on today's date?**
I made the date an input. `due_today()` uses the real date, and `due_today(date(2028, 8, 10))` asks what would be due on that day. Without it I couldn't check anything: nothing logged today can be due today, so the answer was always `[]`, and a broken function returning `[]` would look the same.

**2. Why `today=None` and not `today=date.today()` in the `def` line?**
Python works out a default value once, when it first reads the `def` line, not on every call. The MCP server keeps running for days, so it would keep using the day the server started. With `None`, the function looks up the date each time it's called.

**3. Why don't you check for a `None` date in `due_today`?**
The problem numbers come from the attempts table, so every problem has at least one attempt and always has a next date.

**4. Is `due_today` tested?**
Not automatically, by choice. The date maths it relies on is tested in `schedule` and `replay`. `due_today` itself only loops, compares and sorts, and it reads the real database, so a test would need a separate test database. I checked it by hand with the `today` input: the day before a due date, the day itself and a later year. If I change it, I run those checks again.

**5. What problems did you hit, and how did you fix them?**
- **It printed nothing.** I called `due_today()` without `print`. Fix: print it.
- **`[]` proved nothing.** Nothing in my data was due, so I couldn't tell a working function from a broken one. Fix: the `today` input, then I checked the day before a due date, the day itself and a later year.
- **`NameError: datetime`.** I used `datetime.now()`, which wasn't imported, and it also includes the time of day, which can't be compared with a date. Fix: `date.today()`.
- **The input was ignored.** An old `today = date.today()` line further down replaced whatever I passed in, so asking about 2030 still gave `[]`. Fix: deleted it. The new input caught this bug straight away.

### Step 5 · The order of the due list

**What it does:** `due_today` sorts the due problems by their next date, earliest first, with `due.sort(key=lambda pair: pair[1])`.

**1. Why most overdue first, and not the hardest problems first?**
Ease already decides how often a problem returns, so I order the due list by date, to stop overdue ones being left behind. Sorting by ease would count difficulty twice.

**2. Where do new problems go?**
They aren't in the list. A problem I've never tried has no attempts, so it isn't in the database. The list only holds reviews, and choosing a new problem is a separate decision I make with Claude.

**3. How do you sort by the date?**
Each item is a pair of problem number and date. `key=lambda pair: pair[1]` tells `sort` to compare the date. Without a key, Python compares the first item, the number.

**4. What problems did you hit, and how did you fix them?**
- **The sort was inside the loop.** The result was still right, because the last pass sorted the full list, but it sorted once per problem instead of once. Fix: moved it out of the loop, next to `return`.
- **My data couldn't show the sort working,** because the database already returned the problems in date order. Fix: checked on a copy with a problem that the database returns last but that is due first.

---

## Phase 3 · Connect Claude

**Summary:** `server.py` offers three MCP tools, `log_attempt`, `due_today` and `get_history`, which call `coach.py`. Claude Code starts it over stdio. Its instructions hold the coaching rules, and inputs that `coach.py` refuses reach Claude as clear error messages. An attempt logged in one chat is still there in a new one.

### Step 1 · A virtual environment and the MCP library

**What it does:** `.venv/` is a private Python for this project, and `requirements.txt` lists the one library it needs, `mcp>=2,<3`.

**1. Why a virtual environment?**
Phase 3 needs a library that isn't part of Python. Debian blocks installing libraries into the system Python, because its own tools depend on it. A virtual environment is a separate copy, just for this project: whatever I install stays in `.venv/`, and if it breaks I delete the folder and create it again.

**2. What is `requirements.txt` for, and why `>=2,<3`?**
It lists what the project needs, so anyone can set it up with `pip install -r requirements.txt`. `.venv/` stays out of git because it can be rebuilt from this file. The pin allows any version 2 but not 3, because a new major version can break code: version 2 itself renamed `FastMCP` to `MCPServer`, so v1 tutorials fail with `ModuleNotFoundError`.

**3. What problems did you hit, and how did you fix them?**
- **`python3 -m venv` failed** on this machine, because Debian ships the venv part of Python as a separate package. Fix: `sudo apt install python3-venv`.
- **Most tutorials use the old library.** They import `FastMCP` from `mcp.server.fastmcp`, which doesn't exist in version 2. Fix: I followed the current documentation and use `from mcp.server import MCPServer`.

### Step 2 · A first "hello" tool

**What it does:** `server.py` creates an `MCPServer` with one tool, `hello(name)`, and runs it over stdio. Claude Code starts it with the venv's Python and calls the tool.

**1. What happens when Claude calls your tool?**
Claude Code starts `server.py` and asks which tools it has. My server answers with each tool's name, description and inputs. When Claude decides to use one, Claude Code sends the call over stdio, my function runs, and the return value goes back to Claude.

**2. How does Claude know what a tool does and what to pass?**
From my code. The docstring becomes the tool's description, and the type hints become the input rules: `name: str` tells Claude that `name` is required text. A call without `name` is refused before my function runs.

**3. What is stdio, and why can't the server print?**
Standard input and output. Claude Code writes requests to the server's input and reads answers from its output. A `print` puts text that isn't a message on that channel, and the client reports `Failed to parse JSONRPC message`. Debug output goes to `sys.stderr` instead.

**4. Why register it with absolute paths and the venv's Python?**
Claude Code starts the server itself, maybe from another folder, so relative paths could point to the wrong place. The system Python doesn't have the `mcp` library, only the venv does.

### Step 3 · Finding `coach.db` from any folder

**What it does:** `DB_PATH = Path(__file__).parent / "coach.db"` builds the database path from where `coach.py` is, and `connect()` uses it.

**1. Why not just `sqlite3.connect("coach.db")`?**
A name without a folder is looked up in the folder the program was started from. Claude Code may start the server somewhere else, for example if the tool is registered for every folder. SQLite would then quietly create a new, empty database there: no error, `due_today` returns nothing, and my attempts end up split across several files.

**2. What is `__file__`?**
A variable Python sets in every file, holding that file's own path. `.parent` gives its folder, and `pathlib` joins paths with `/`.

**3. How did you check it?**
I ran `coach.py` from the folder above the project and checked that no `coach.db` appeared there.

### Step 4 · The three real tools

**What it does:** `server.py` offers `due_today`, `get_history(topic=None)` and `log_attempt(problem_number, title, topic, rating, mistake=None, lesson=None)`. Each one calls a function in `coach.py` and turns the result into dictionaries with named fields.

**1. Why does `server.py` turn tuples into dictionaries?**
A plain tuple reached Claude as loose values, such as `187` and `"2028-08-10"`, with nothing saying what they were. A dictionary gives each value a name, such as `{"problem_number": 187, "next_date": "2028-08-10"}`. `coach.py` stays as it is, and `server.py` only shapes the result for Claude.

**2. Why `import coach` and not `from coach import due_today`?**
The tool's name comes from the function name, so my tool is also called `due_today`. With `from coach import due_today`, my tool would replace the imported function, and calling it would call itself.

**3. How does Claude decide which tool to call?**
It reads each tool's description, which is my docstring, and its inputs, which come from my type hints. So the docstring says what the tool returns and when to use it, for example "when the user asks what to practise today". For `log_attempt`, it also lists the valid ratings and says to ask for a rating rather than guess one.

**4. What does Claude see when an input is wrong?**
The library hides the text of ordinary errors like `ValueError`, so Claude only saw "Error executing tool". I catch the `ValueError` from `save_attempt` and raise the library's `ToolError` with the same message. Claude then sees "rating must be one of ('again', 'hard', 'good', 'easy'), got 'banana'" and can ask for a valid rating. Wrong types, such as text instead of a number, are refused by the library before my code runs, because of the type hints.

**5. Why does `log_attempt` return the next review date?**
So Claude can tell me straight away when the problem comes back. After saving, `review_state` replays all attempts at that problem, including the new one.

**6. What problems did you hit, and how did you fix them?**
- **I didn't know what each history row contained.** `SELECT *` gives all 8 columns in table order. Fix: unpack the row in the `for` line, using `_` for the `id` I skip.
- **`history.append()` had nothing inside.** Fix: append the dictionary.

### Step 5 · A fixed list of topics

**What it does:** `TOPICS` in `coach.py` holds 20 topic names, based on the NeetCode 150 categories. `clean_topic` matches what it's given against them, ignoring capitals and spaces, and returns the official spelling. It's used when saving and when filtering the history.

**1. Why a fixed list of topics?**
At the start of a new chat, Claude doesn't know which topic names I used before. Capitals were already handled by `COLLATE NOCASE`, but different words weren't: "DP" and "Dynamic Programming" would be saved as two topics, and filtering by one would miss the other. With a fixed list, the check happens in my code, the docstring shows Claude the names, and a wrong one comes back as a clear error.

**2. Why not put both "DP" and "Dynamic Programming" on the list?**
Then they would be two separate topics again. Each topic has exactly one name, and Claude maps what I say onto it.

**3. Why does `clean_topic` return the name from the list, and not lower-case it like `clean_rating`?**
So the database always holds the official spelling, such as "Sliding Window", whatever Claude sent. For example, "two pointers" is saved as "Two Pointers".

**4. If "DP" is refused, what happens when you say "I solved a DP problem"?**
Nothing goes wrong. Saying "DP" in the chat is fine: only the value Claude passes as `topic` is checked. Claude reads the list in the description and sends "1-d DP" or "2-d DP", depending on the problem. If it sent "DP" anyway, the error would show it the list, and it would retry with a valid name.

**5. You solved a 1-D DP problem and said "DP". How does Claude know to log "1-d DP"?**
It uses two things. The tool description lists the allowed names, so it knows "DP" alone isn't one of them and must choose "1-d DP" or "2-d DP". Then it uses what it knows about the problem. For Climbing Stairs (LeetCode 70), the answer for each step depends only on the two steps before it, so the table of answers is one row: 1-D. A problem like Unique Paths fills a grid: 2-D. This choice is Claude's judgement, not my code. My code only guarantees that the saved topic is one of the names on the list. If Claude can't tell, for example because it doesn't know the problem, it should ask me, and its reply after logging shows the topic it used, so I can correct it.

**6. What problems did you hit, and how did you fix them?**
- **The `get_history` description still used "DP" as its example,** which the new list refuses. Fix: changed it to "Sliding Window".
- **`get_history` read the database twice,** once inside `try` and once after it. Fix: one call, inside the `try`.
- **The topic list in the docstring is a hand-made copy of `TOPICS`,** and a stray space had already crept in. Fix: corrected it. If they ever drift apart, the error message still shows Claude the real list.

### Step 6 · The coaching rules

**What it does:** `MCPServer("dsa-coach", instructions=...)` holds five rules: hints one at a time and never the full solution unless I ask, simple words, name a simpler approach only as a hint, ask for time and space complexity after a solve, and log finished problems.

**1. Where do the coaching rules live, and why there?**
In the server's `instructions`, which Claude Code gives to Claude whenever the server is connected. They travel with the server, so they apply in any folder, unlike `CLAUDE.md`, which only applies in this project.

**2. How did you check they work?**
I asked for help with LeetCode 3. Claude gave one small hint, linked to my earlier mistake on that problem, and no code.

**3. What problems did you hit, and how did you fix them?**
- **One rule said "when *you* ask",** meaning Claude, instead of "when I ask". Fix: corrected it.
- **Two rules said the same thing,** which could read as two different rules. Fix: merged them.
- **"Tell me if a simpler approach exists" could turn into a full explanation,** breaking the hints-only rule. Fix: name the approach only, as a hint.

---

## Still to answer

- What was the hardest bug? *(Phase 4)*
- What if someone reviews a problem before it's due? *(Phase 4)*
- What would you change if 10,000 people used it? *(Phase 5)*
