import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "coach.db"

TOPICS = ("Arrays", "Two Pointers", "Sliding Window", "Stack", "Queue", "Binary Search", "Linked List", "Trees", "Tries", "Heap / Priority Queue", "Recursion", "Backtracking", "Graphs", "Advanced Graphs", "1-d DP", "2-d DP", "Greedy", "Intervals", "Math & Geometry", "Bit Manipulation")

RATINGS = ("again", "hard", "good", "easy")


def connect():
    db = sqlite3.connect(DB_PATH)

    db.execute("""
            CREATE TABLE IF NOT EXISTS attempts(
                id INTEGER PRIMARY KEY,
                attempted_on TEXT NOT NULL,
                problem_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                topic TEXT NOT NULL COLLATE NOCASE,
                rating TEXT NOT NULL,
                mistake TEXT,
                lesson TEXT
            )
    """)
    return db


def clean_topic(topic):
    for name in TOPICS:
        if  name.lower() == topic.strip().lower():
            return name
    raise ValueError(f"topic must be one of {TOPICS}, got '{topic}'")


def clean_rating(rating):
    rating = rating.strip().lower()
    if rating not in RATINGS:
        raise ValueError(f"rating must be one of {RATINGS}, got '{rating}'")
    return rating


def save_attempt(problem_number, title, topic, rating, mistake=None, lesson=None):
    topic = clean_topic(topic)
    rating = clean_rating(rating)
    
    db = connect()
    db.execute(
        "INSERT INTO attempts (attempted_on, problem_number, title, topic, rating, mistake, lesson) VALUES (?,?,?,?,?,?,?)", (date.today().isoformat(), problem_number, title, topic, rating, mistake, lesson)
    )
    db.commit()
    db.close()


def get_attempts(topic=None):
    db = connect()
    if topic is None:
        rows = db.execute("SELECT * FROM attempts ORDER BY attempted_on, id").fetchall()
    else:
        topic = clean_topic(topic)
        rows = db.execute("SELECT * FROM attempts WHERE topic = ? ORDER BY attempted_on, id", (topic,)).fetchall()
    db.close()
    return rows


def schedule(streak, wait, ease, rating):
    rating = clean_rating(rating)

    if rating == "again":
        streak = 0
        wait = 1
        ease = ease - 0.20
    else:
        streak = streak+1

        if streak == 1:
            wait = 1
        elif streak == 2:
            wait = 6
        elif rating == "hard":
            wait = round(wait * 1.2)
        else:
            wait = round(wait * ease)

        if rating == "hard":
            ease = ease - 0.15
        elif rating == "easy":
            ease = ease + 0.15

    return streak, wait, round(max(1.3, ease), 2)


def replay(history):
    streak, wait, ease = 0, 0, 2.5
    next_date = None

    for attempted_on, rating in history:
        streak, wait, ease = schedule(streak, wait, ease, rating)
        next_date = date.fromisoformat(attempted_on) + timedelta(days=wait)

    return streak, wait, ease, next_date

def review_state(problem_number):
    db = connect()
    rows = db.execute(
        "SELECT attempted_on, rating FROM attempts WHERE problem_number = ? ORDER BY attempted_on, id",
        (problem_number,),
    ).fetchall()
    db.close()
    return replay(rows)

def due_today(today=None):
    if today is None:
        today = date.today()
    
    db = connect()
    questions = db.execute("SELECT DISTINCT problem_number FROM attempts").fetchall()
    db.close()

    due = []
    for row in questions:
        problem_number = row[0]
        streak, wait, ease, next_date = review_state(problem_number)
        if next_date <= today:
            due.append((problem_number, next_date))
        
    due.sort(key=lambda pair: pair[1])
    return due



if __name__ == "__main__":
    print(due_today())
    print(due_today(date(2028, 8, 10)))
    print(due_today(date(2029, 1, 4)))
