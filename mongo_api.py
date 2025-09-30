from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, PlainSerializer
from typing import List, Optional, Annotated
from bson import ObjectId, errors as bson_errors
from pymongo import MongoClient
import os

# MongoDB setup
MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["bilingual_medical_terms"]
collection = db["en_de"]

# FastAPI app
app = FastAPI(title="Bilingual Term API with MongoDB")

# ObjectId handling for Pydantic
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
PyObjectId = Annotated[
    ObjectId,
    PlainSerializer(lambda x: str(x), return_type=str)
]

# Pydantic Models
class SynonymPair(BaseModel):
    en: Optional[str] = ""
    de: Optional[str] = ""

class Term(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    xref: Optional[List[str]] = []
    subset: Optional[str] = None
    name_en: str
    name_de: Optional[str] = ""
    synonyms: Optional[List[SynonymPair]] = []

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "name_en": "fever",
                "name_de": "Fieber",
                "subset": "condition",
                "synonyms": [{"en": "pyrexia", "de": "erhöhte Temperatur"}],
                "xref": ["UMLS:C0015967"]
            }
        }

# Search Endpoints

@app.get("/terms/search_en", response_model=List[Term])
def search_term_en(term_en: str = Query(..., alias="term_en")):
    """Search by English term."""
    return list(collection.find({"name_en": term_en}))


@app.get("/terms/search_de", response_model=List[Term])
def search_term_de(term_de: str = Query(..., alias="term_de")):
    """Search by German term."""
    return list(collection.find({"name_": term_de}))

@app.get("/terms/search_subset", response_model=List[Term])
def search_by_subset(subset: str = Query(..., alias="subset")):
    """Search terms by subset label (e.g., disease, anatomy, etc.)."""
    return list(collection.find({"subset": subset}))

# Statistical Endpoints

@app.get("/terms/stats/subset-count")
def get_subset_counts():
    """Get count of terms per subset."""
    pipeline = [
        {"$group": {"_id": "$subset", "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "subset": "$_id", "count": 1}},
        {"$sort": {"count": -1}}
    ]
    return list(collection.aggregate(pipeline))


@app.get("/terms/stats/full-word-count")
def count_all_words():
    """Count all English and German terms (including synonyms)."""
    cursor = collection.find({}, {"name_en": 1, "name_de": 1, "synonyms": 1})
    en_terms = 0
    de_terms = 0

    for doc in cursor:
        if isinstance(doc.get("name_en"), str) and doc["name_en"].strip():
            en_terms += 1
        if isinstance(doc.get("name_de"), str) and doc["name_de"].strip():
            de_terms += len([t.strip() for t in doc["name_de"].split(";") if t.strip()])
        for pair in doc.get("synonyms", []):
            if isinstance(pair.get("en"), str) and pair["en"].strip():
                en_terms += 1
            if isinstance(pair.get("de"), str):
                de_terms += len([w.strip() for w in pair["de"].split(";") if w.strip()])

    return {
        "total_english_terms": en_terms,
        "total_german_terms": de_terms
    }
