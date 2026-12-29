# PLAN: DSA Coach

Started: 21 December 2026

## What we are building

A program that remembers your LeetCode practice and tells Claude what you should review today.

**The problem:** you solve a problem, forget it in three weeks, and Claude doesn't have a proper record of what you got wrong.

**When it is finished, you can say this to Claude:**

- "I solved Coin Change. It was hard, I got the base case wrong." Claude saves it.
- "What should I review today?" Claude lists the problems that are due.
- "What do I keep getting wrong in DP?" Claude reads your history and answers.

## How the parts fit together

```
You  ->  Claude  ->  server.py  ->  coach.py  ->  coach.db
         (chat)      (the MCP       (your         (the saved
                      connection)    logic)        data)
```

| File | Its job | Built in |
|---|---|---|
| `coach.py` | Saves attempts, reads them, works out review dates | Phases 1 and 2 |
| `test_coach.py` | Checks that the review dates are right | Phase 2 |
| `server.py` | Lets Claude call the functions in `coach.py` | Phase 3 |
| `README.md` | Explains the project to visitors | Phase 5 |

We build from right to left: data first, Claude last. Each part works on its own before the next one is added.

## How long it will take

**Updated 27 December 2026, after Phase 2.** Phases 0 and 1 took about 6-7 hours and Phase 2 about 5-6, so about 11-13 hours so far. Phase 2 ran about an hour over its estimate, so Phase 3 goes back to its first estimate. It's also the least certain phase, because it means installing and connecting new software.

| Phase | First estimate | Now |
|---|---|---|
| 0. Understand and set up | 2-3 hours | done |
| 1. Save attempts | 5-7 hours | done: 0 and 1 took about 6-7 hours |
| 2. Schedule reviews | 5-7 hours | done: about 5-6 hours |
| 3. Connect Claude | 5-7 hours | 5-7 hours |
| 4. Use it for real | 3-4 hours of fixes, over 2 weeks | 2-3 hours of fixes, over 2 weeks |
| 5. Make it ready to show | 5-7 hours | 4-5 hours |
| **Total** | **25-35 hours** | **about 22-28 hours** |

At 1-2 hours a day, Phase 3 is done in early January, and the project is finished **around 20-25 January 2027**. Phase 4's two weeks of real use can't be sped up, but you can write the README during them.

---

## Phase 0: Understand and set up

- [x] Pick the project idea
- [x] Study two similar projects and decide what to do differently
- [x] Read sections 1 to 4 of `NOTES.md`
- [x] Type out and run the two book examples in `NOTES.md`
- [x] Turn the folder into a git repository
- [x] Add a `.gitignore` so `coach.db` is never uploaded

**Done when:** you can explain the diagram above to a friend without looking.

## Phase 1: Save attempts

- [x] Choose the columns for the `attempts` table (it must include `rating`)
- [x] Create `coach.py`, which opens `coach.db` and creates the table
- [x] Insert one made-up attempt
- [x] Read all attempts back and print them
- [x] Split the code into functions: one saves, one reads
- [x] Read attempts for a single topic, such as "DP"
- [x] Decide what happens with a bad rating, such as "banana"

**Done when:** you run it twice and the second run shows both rows.

## Phase 2: Schedule reviews

- [x] Work out three review dates by hand, on paper
- [x] Write a function that takes a rating and returns the next wait in days
- [x] Write tests for it, including "again" and the lowest allowed ease
- [x] Work out a problem's streak, wait, ease and next review date by replaying its attempts
- [x] Test the replay with plain values, without the database
- [x] Write `due_today`, which lists the problems to review now
- [x] Decide the order: most overdue first. New problems aren't in the database, so the list only holds reviews

**Done when:** the tests pass and the dates match your paper version.

## Phase 3: Connect Claude

- [x] Install `python3-venv` and create a virtual environment
- [x] Install the MCP library for Python
- [x] Make a tiny server with one "hello" tool and call it from Claude Code
- [x] Make `coach.py` find `coach.db` whichever folder it is started from
- [x] Add the real tools: `log_attempt`, `due_today`, `get_history`
- [x] Make Claude see the error message when a tool refuses an input, such as a bad rating. The MCP library hides the text of ordinary errors like `ValueError` and only says the tool failed
- [x] Add type hints to the tool functions, so Claude is told what type each input is (today `rating=None` fails with an unclear `AttributeError`)
- [x] Write clear tool descriptions, because Claude chooses tools by reading them
- [x] Write the coaching rules: hints only, never the full solution

**Done when:** you log an attempt by chatting, open a new chat, and Claude still knows about it.

## Phase 4: Use it for real (2 weeks, started 29 December 2026, ends about 12 January 2027)

- [ ] Log every problem you practise
- [ ] Keep a list of what annoys you or breaks
- [ ] Fix the top three
- [ ] Write down one bug you hit, how you found it and how you fixed it

**Done when:** you have two weeks of real data and a true story for "tell me about a hard bug".

## Phase 5: Make it ready to show

- [x] Write the README: the problem, a diagram, how to run it
- [x] Credit the Reddit thread that inspired it
- [ ] Record a demo of about 2 minutes
- [x] Make the GitHub repo public, after checking that no personal data is included
- [x] Decide whether `CLAUDE.md`, `NOTES.md`, `INTERVIEW_NOTES.md` and `PLAN.md` stay in the public repo
- [ ] Write 2-3 resume lines that claim only what you built
- [ ] Do a mock interview about the project with Claude

**Done when:** you can answer every question in `INTERVIEW_NOTES.md` without reading.

## Phase 6: Optional, search by meaning

Add this only if Phase 4 shows that normal search misses useful notes. Allow 8-12 extra hours.

- [ ] Collect real searches where normal search failed
- [ ] Learn what embeddings are
- [ ] Add it, then compare before and after

---

## Rules we follow

1. You write the code. Claude explains, gives hints and reviews.
2. A box is ticked only when it works **and** you can explain it.
3. After each step we add its interview questions, problems and fixes to `INTERVIEW_NOTES.md`. After each phase we update `NOTES.md`.

## Decisions so far

| Decision | Why |
|---|---|
| SQLite, not a CSV file | We keep every attempt and can ask questions across them |
| Ratings: again, hard, good, easy | Simple to choose, and they drive the schedule directly |
| Add a new row for each attempt, never overwrite | Otherwise we can't see whether you are improving |
| No search by meaning yet | A few hundred notes don't need it |
| Identify a problem by its LeetCode number, and keep the title for display | A typed title can be spelled two ways, and then one problem looks like two |
| Dates are `TEXT` in year-month-day form | SQLite has no real date type, so a `DATE` column accepts anything, even "next tuesday" |
| `mistake` and `lesson` are separate optional columns | "What do I keep getting wrong?" only needs to read mistakes |
| From the third success, "hard" multiplies the wait by 1.2 instead of by the ease, as Anki does | In plain SM-2, "hard" gives the same next wait as "good", so a problem I struggled with still waited 15 days |
| Ratings are checked in Python, after removing spaces and capital letters | "Good" clearly means good, so refusing it only causes a pointless retry. A clear Python message helps Claude fix a real mistake |
| No automatic test for `due_today`; it's checked by hand with its `today` input | The date maths it relies on is tested in `schedule` and `replay`. A test would need a separate test database just for a loop, a comparison and a sort |
| The due list is sorted most overdue first, not by lowest ease | The ease already decides how often a problem returns, so sorting by it would count difficulty twice and leave overdue problems behind |
| Work out each problem's schedule from its attempts every time, instead of saving it | One record that can't disagree with itself, and a rule change updates every date. If it ever gets slow, add a table as a cache that can be rebuilt from the attempts |
| No time taken, LeetCode difficulty or confidence score yet | Not needed for scheduling; add one only if real use shows we miss it |
