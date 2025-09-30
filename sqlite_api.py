from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
import sqlite3

app = FastAPI(title="Bilingual Term API with SQLite")

# SQLite connection helper function
def get_db():
    return sqlite3.connect("bilingual_medical_terms_en_de.db")

# Pydantic Models
# Represents an English–German synonym pair
class SynonymPair(BaseModel):
    en: Optional[str] = ""
    de: Optional[str] = ""

# Represents a complete terminology entry
class Term(BaseModel):
    id: str
    name_en: str
    name_de: Optional[str] = ""
    subset: Optional[str] = None
    xref: Optional[List[str]] = []
    synonyms: Optional[List[SynonymPair]] = []

# Search Endpoints
@app.get("/terms/search_en", response_model=List[Term])
def search_term_en(term_en: str = Query(..., alias="term_en")):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM terms WHERE name_en = ?", (term_en,))
    rows = cur.fetchall()
    terms = []

    for row in rows:
        term_id, name_en, name_de, subset = row

        cur.execute("SELECT xref_value FROM xrefs WHERE term_id = ?", (term_id,))
        xrefs = [r[0] for r in cur.fetchall()]

        cur.execute("SELECT en, de FROM synonyms WHERE term_id = ?", (term_id,))
        syns = [{"en": s[0], "de": s[1]} for s in cur.fetchall()]

        terms.append(Term(
            id=term_id, name_en=name_en, name_de=name_de,
            subset=subset, xref=xrefs, synonyms=syns
        ))

    conn.close()
    return terms

@app.get("/terms/search_de", response_model=List[Term])
def search_term_de(term_de: str = Query(..., alias="term_de")):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM terms WHERE name_de = ?", (term_de,))
    rows = cur.fetchall()
    conn.close()
    return [Term(id=r[0], name_en=r[1], name_de=r[2], subset=r[3]) for r in rows]

@app.get("/terms/search_subset", response_model=List[Term])
def search_by_subset(subset: str = Query(...)):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM terms WHERE subset = ?", (subset,))
    rows = cur.fetchall()
    conn.close()
    return [Term(id=r[0], name_en=r[1], name_de=r[2], subset=r[3]) for r in rows]

# Statistical Endpoints
@app.get("/terms/stats/subset-count")
def get_subset_counts():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT subset, COUNT(*) FROM terms GROUP BY subset ORDER BY COUNT(*) DESC")
    result = [{"subset": r[0], "count": r[1]} for r in cur.fetchall()]
    conn.close()
    return result


@app.get("/terms/stats/full-word-count")
def count_all_words():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT name_en, name_de FROM terms")
    en_count = 0
    de_count = 0
    for en, de in cur.fetchall():
        if en and en.strip(): en_count += 1
        if de and de.strip(): de_count += len([d for d in de.split(";") if d.strip()])

    cur.execute("SELECT en, de FROM synonyms")
    for syn_en, syn_de in cur.fetchall():
        if syn_en and syn_en.strip(): en_count += 1
        if syn_de: de_count += len([d for d in syn_de.split(";") if d.strip()])

    conn.close()
    return {"total_english_terms": en_count, "total_german_terms": de_count}
