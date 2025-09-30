import pandas as pd
import json

csv_path = "..."  # Path to input CSV
json_path = "..."  # Path to output JSON

# Load CSV file into DataFrame, utf-8-sig
df = pd.read_csv(csv_path, encoding="utf-8-sig")  

# List to collect nested records
nested_records = []

# Convert each row to nested structure
for _, row in df.iterrows():
    # Basic structure
    record = {
        "id": row.get("id", ""),
        "name_en": row.get("name", ""),
        "name_de": row.get("german_name", ""),
        "subset": row.get("subset", ""),
        "xref": [],
        "synonyms": []
    }

    # Handle xrefs (split string or loop through xref1, xref2, etc.)
    xref_raw = row.get("xref", "")
    if pd.notna(xref_raw):
        record["xref"] = [x.strip() for x in str(xref_raw).split(";") if x.strip()]

    # Handle synonyms
    for i in range(1, 21):  
        syn_en = row.get(f"synonym_{i}")
        syn_de = row.get(f"synonym_{i}_de")
	
	# Only include if either English or German synonym exists
        if pd.notna(syn_en) or pd.notna(syn_de):
            record["synonyms"].append({
                "en": str(syn_en).strip() if pd.notna(syn_en) else "",
                "de": str(syn_de).strip() if pd.notna(syn_de) else ""
            })

    nested_records.append(record)

# Write nested structure to JSON file
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(nested_records, f, ensure_ascii=False, indent=2)

print(f"JSON written to: {json_path}")
