import os
import sqlite3

# Ensure the 'data' folder exists
os.makedirs("data", exist_ok=True)

# Connect to the main database
conn = sqlite3.connect("data/papers.db")

# Create the entities table if it doesn't already exist
conn.execute("""
CREATE TABLE IF NOT EXISTS entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id INTEGER,
    entity_text TEXT,
    entity_label TEXT,
    start_pos INTEGER,
    end_pos INTEGER,
    source TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(id)
)
""")

conn.commit()
conn.close()

print("✅ Entities table created successfully in data/papers.db")
