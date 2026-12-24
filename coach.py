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
                topic TEXT NOT NULL,
                rating TEXT NOT NULL,
                mistake TEXT,
                lesson TEXT
            )
    """)

    return db


def save_attempt(problem_number, title, topic, rating, mistake=None, lesson=None):
    db = connect()
    db.execute(
        "INSERT INTO attempts (attempted_on, problem_number, title, topic, rating, mistake, lesson) VALUES (?,?,?,?,?,?,?)", (date.today().isoformat(), problem_number, title, topic, rating, mistake, lesson)
    )
    db.commit()
    db.close()

def get_attempts():
    db = connect()
    rows = db.execute("SELECT * FROM attempts").fetchall()
    db.close()
    return rows
    
if __name__ == "__main__":
    save_attempt(187, "Repeated DNA Sequences", "Sliding Window", "good", "String Syntax error", 
                "Learn about substrings and sliding window")
    print(get_attempts())