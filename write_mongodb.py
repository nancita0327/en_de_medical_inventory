from pymongo import MongoClient
import json

# Load nested JSON
with open("/path/to/bilingual_medical_terms_en_de.json", "r", encoding="utf-8") as f:
    nested_records = json.load(f)

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/") 

# Access database and collection
db = client["bilingual_medical_terms"]
collection = db["en_de"]

# Insert data: check if it's a list of records or a single record
if isinstance(nested_records, list):
    collection.insert_many(nested_records)
else:
    collection.insert_one(nested_records)

print("Data inserted successfully.")

# Sample query: 
# result = collection.find_one({"en": "fever"})
# print(result)