Project Identifier: bilingual_medical_terminology
Author: Nan Ye, Xin He
Date: 29.07.2025

This project implements a comprehensive pipeline for the extraction, enrichment, and structuring of English–German medical terminology. The processed data is provided in multiple formats, including CSV, JSON, TBX, SQLite, and MongoDB, to support diverse use cases. The pipeline facilitates both terminology management through TBX and programmatic access via APIs and database interfaces. Additionally, the project includes a comparative evaluation of the efficiency and suitability of the various data formats.

Extensions: API, SPARQL, 

##Workflow description
bilingual_medical_terminology_workflow.pdf

## Source Files
| Filename         | Description                                                                 |
|------------------|-----------------------------------------------------------------------------|
| `en_terms.csv`   | English terms extracted from seven OBO files related to time-sensitive medical terminology. |
| `en_de_terms.csv`| Bilingual term list including German translations from Wikidata.            |

## Python Scripts

| Script            | Purpose                                                                 |
|-------------------|-------------------------------------------------------------------------|
| `extract_en_terms.py`    | Extracts term names and synonyms from an OBO file, then outputs the sorted list to a CSV.             |
| `translate_terms_wikidata_sparql.py`    |  Script to query Wikidata for German translations of English medical terms using SPARQL, with domain filtering and CSV output. |
| `write_csv.py`    | Extracts English terms from OBO and maps them to German equivalents; outputs a bilingual CSV with all other information. |
| `write_json.py`   | Converts the bilingual CSV into a structured JSON format.               |
| `write_mongodb.py`| Loads the JSON records into a MongoDB collection.                       |
| `write_sqldb.py`  | Loads the bilingual CSV into a normalized SQLite database.              |
| `write_tbx.py`    | Generates a TBX (TermBase eXchange) XML file from the CSV.              |
| `mongo_api.py`    | Creates a RESTful API (using FastAPI) backed by the Mongo database.    |
| `sqlite_api.py`    | Creates a RESTful API (using FastAPI) backed by the SQLite database.    |
| `memory.ipynb`      | Compute the memory storage used for different formats.      |
| `load_time.ipynb`    | Compute the average loading time for different formats.    |

## Output Files

| Filename                        | Format  | Description                                                                 |
|----------------------------------|---------|-----------------------------------------------------------------------------|
| `bilingual_medical_terms_en_de.csv`  | CSV     | Bilingual list with English terms, German translations, and term relations. |
| `bilingual_medical_terms_en_de.json` | JSON    | Structured JSON for multilingual terminology exchange.                      |
| `json_schema.json` | JSON    | JSON Schema for validating the JSON output.                      |
| `bilingual_medical_terms_en_de.db`   | SQLite  | Structured term database with foreign keys and cross-references.           |
| `bilingual_medical_terms_en_de.tbx`  | TBX     | TBX-Basic 2.0 file for CAT tools and terminology systems.                  |
| `tbx_schema.xsd` | XSD | XML Schema for validating the TBX output.                                   |


Example API queries: 
http://localhost:8000/terms/search_en?term_en=fever
http://localhost:8000/terms/search_de?term_de=Fieber
http://localhost:8000/terms/search_subset?subset=symptom
http://localhost:8000/terms/stats/subset-count
http://localhost:8000/terms/stats/full-word-count
...
# localhost:8000 is a default port often used by development servers like FastAPI
