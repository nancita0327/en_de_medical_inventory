import pandas as pd
import sqlite3
import os

csv_path = "..."   # Path to input CSV file
sqlite_path = "..."   # Path to output SQLite database file

# Load CSV into DataFrame, utf-8-sig
df = pd.read_csv(csv_path, encoding="utf-8-sig")

# Connect to new SQLite database
conn = sqlite3.connect(sqlite_path)
cursor = conn.cursor()

# Create 'terms' table with composite primary key (id, subset)
cursor.execute("""
CREATE TABLE terms (
    id TEXT,
    name_en TEXT,
    name_de TEXT,
    subset TEXT,
    PRIMARY KEY (id, subset)
)
""")

# Foreign key now references both id and subset by using term_id and term_subset columns
# To keep it simple, we'll add term_subset column to xrefs and synonyms tables

# Create 'xrefs' table with foreign key referencing terms(id, subset)
cursor.execute("""
CREATE TABLE xrefs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    term_id TEXT,
    term_subset TEXT,
    xref_value TEXT,
    FOREIGN KEY(term_id, term_subset) REFERENCES terms(id, subset)
)
""")

# Create 'synonyms' table with foreign key referencing terms(id, subset)
cursor.execute("""
CREATE TABLE synonyms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    term_id TEXT,
    term_subset TEXT,
    en TEXT,
    de TEXT,
    FOREIGN KEY(term_id, term_subset) REFERENCES terms(id, subset)
)
""")

# Populate tables from DataFrame
# Extract term information
for _, row in df.iterrows():
    term_id = str(row.get("id", "")).strip()
    name_en = str(row.get("name", "")).strip()
    name_de = str(row.get("german_name", "")).strip()
    subset = str(row.get("subset", "")).strip()
 
    # Insert term into 'terms' table
    cursor.execute(
        "INSERT INTO terms (id, name_en, name_de, subset) VALUES (?, ?, ?, ?)",
        (term_id, name_en, name_de, subset)
    )

    # Insert cross-references into 'xrefs' table
    xref_str = row.get("xref", "")
    if pd.notna(xref_str):
        xrefs = [x.strip() for x in str(xref_str).split(";") if x.strip()]
        for x in xrefs:
            cursor.execute(
                "INSERT INTO xrefs (term_id, term_subset, xref_value) VALUES (?, ?, ?)",
                (term_id, subset, x)
            )

    # Insert cross-references into 'synonym' table
    for i in range(1, 21): 
        syn_en = row.get(f"synonym_{i}")
        syn_de = row.get(f"synonym_{i}_de")
        if pd.notna(syn_en) or pd.notna(syn_de):
            cursor.execute(
                "INSERT INTO synonyms (term_id, term_subset, en, de) VALUES (?, ?, ?, ?)",
                (
                    term_id,
                    subset,
                    str(syn_en).strip() if pd.notna(syn_en) else "",
                    str(syn_de).strip() if pd.notna(syn_de) else "",
                )
            )

# Close the database connection
conn.commit()
conn.close()

print("Data inserted successfully.")