import sqlite3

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

db.execute("INSERT INTO attempts (attempted_on, problem_number, title, topic, rating, mistake, lesson) VALUES (?,?,?,?,?,?,?)", ("2026-12-24", 187, "Repeated DNA Sequences", "Sliding Window", "good", "String Syntax error", "Learn about substrings and sliding window"))

db.commit()

for row in db.execute("SELECT * FROM attempts"):
    print(row)

db.close()