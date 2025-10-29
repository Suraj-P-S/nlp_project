import os
import sqlite3

# Create the data folder if it doesn't exist
os.makedirs("data", exist_ok=True)

# Connect to SQLite database (or create it if it doesn't exist)
conn = sqlite3.connect("data/papers.db")

# Create the main 'papers' table with the correct schema
conn.execute("""
CREATE TABLE IF NOT EXISTS papers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cord_uid TEXT,
    title TEXT,
    abstract TEXT,
    publish_time TEXT,
    doi TEXT,
    journal TEXT
)
""")

conn.commit()
conn.close()

print("✅ Database initialized successfully at data/papers.db (with correct schema)")
