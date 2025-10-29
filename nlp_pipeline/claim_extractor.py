import re
import sqlite3
from tqdm import tqdm
import argparse

CLAIM_REGEXES = [
    r"\b(drug|vaccine|remdesivir|hydroxychloroquine|aspirin|steroid|dexamethasone)\b.*?\b(improves|reduces|increases|decreases|lowers|raises|no effect|does not change|has no effect)\b.*?\b(mortality|mortality rate|symptoms|viral load|hospitalization|severity)\b",
    r"([A-Za-z0-9\-\s]{2,60})\b.*?\b(improves|reduces|increases|decreases|lowers|raises|no effect|does not change|has no effect)\b.*?\b([A-Za-z0-9\-\s]{2,60})"
]

def find_claims(text):
    text_l = text.lower()
    results = []
    for rx in CLAIM_REGEXES:
        for m in re.finditer(rx, text_l, flags=re.IGNORECASE):
            groups = m.groups()
            if len(groups) >= 3:
                intervention = groups[0].strip()
                effect = groups[1].strip()
                outcome = groups[2].strip()
            elif len(groups) == 2:
                intervention, effect = groups
                outcome = ""
            else:
                intervention = m.group(1) if m.groups() else ""
                effect = m.group(2) if m.groups() else ""
                outcome = m.group(3) if m.groups() else ""
            results.append((intervention, outcome, effect))
    return results

def insert_claims(conn, rows):
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO claims (paper_id, intervention, outcome, effect, source) VALUES (?, ?, ?, ?, ?)",
        rows
    )
    conn.commit()

def main(limit=50):
    conn = sqlite3.connect("data/papers.db")
    cur = conn.cursor()
    cur.execute("SELECT id, abstract FROM papers WHERE abstract IS NOT NULL LIMIT ?", (limit,))
    rows = cur.fetchall()
    extracted = []
    for paper_id, abstract in tqdm(rows, desc="Scanning abstracts"):
        if not abstract:
            continue
        claims = find_claims(abstract)
        for intervention, outcome, effect in claims:
            extracted.append((paper_id, intervention[:200], outcome[:200], effect[:200], "regex_v1"))
    if extracted:
        insert_claims(conn, extracted)
    print(f"Inserted {len(extracted)} claims into DB.")
    conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    main(limit=args.limit)
