import sqlite3
from datetime import date

def connect():
    db = sqlite3.connect("coach.db")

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

RATINGS = ("again", "hard", "good", "easy")

def save_attempt(problem_number, title, topic, rating, mistake=None, lesson=None):
    topic = topic.strip()

    rating = rating.strip().lower()
    if rating not in RATINGS:
        raise ValueError(f"rating must be one of {RATINGS}, got '{rating}'")
    
    db = connect()
    db.execute(
        "INSERT INTO attempts (attempted_on, problem_number, title, topic, rating, mistake, lesson) VALUES (?,?,?,?,?,?,?)", (date.today().isoformat(), problem_number, title, topic, rating, mistake, lesson)
    )
    db.commit()
    db.close()

def get_attempts(topic=None):
    db = connect()
    if topic is None:
        rows = db.execute("SELECT * FROM attempts").fetchall()
    else:
        topic = topic.strip()
        rows = db.execute("SELECT * FROM attempts WHERE topic = ?", (topic,)).fetchall()
    db.close()
    return rows

    
if __name__ == "__main__":
    save_attempt(187, "Repeated DNA Sequences", "Sliding Window", "good", "String Syntax error", 
                "Learn about substrings and sliding window")
    save_attempt(70, "Climbing Stairs", "DP", "GOOD")
    save_attempt(70, "Climbing Stairs", "DP", "hard")

    try:
        save_attempt(70, "Climbing Stairs", "DP", "banana")
    except ValueError as error:
        print("refused:", error)


    print(get_attempts("DP"))
    print(get_attempts("dp"))