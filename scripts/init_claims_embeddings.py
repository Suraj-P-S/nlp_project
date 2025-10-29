import os
import sqlite3

# Ensure the 'data' folder exists
os.makedirs("data", exist_ok=True)

# Connect to the main database
conn = sqlite3.connect("data/papers.db")

cursor = conn.cursor()

# Create claims table
cursor.execute("""
CREATE TABLE IF NOT EXISTS claims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id INTEGER,
    claim_text TEXT,
    confidence REAL,
    evidence TEXT,
    source TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(id)
)
""")

# Create embeddings_map table
cursor.execute("""
CREATE TABLE IF NOT EXISTS embeddings_map (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id INTEGER,
    section TEXT,
    embedding BLOB,
    model_name TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(id)
)
""")

conn.commit()
conn.close()

print("✅ Tables 'claims' and 'embeddings_map' created successfully in data/papers.db")
