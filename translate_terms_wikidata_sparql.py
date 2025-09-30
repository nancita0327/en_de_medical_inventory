import os
import pandas as pd
from SPARQLWrapper import SPARQLWrapper, JSON
from tqdm import tqdm
import time
from datetime import datetime

# Constants and Configurations
SPARQL_AGENT = "TextTechTranslationBot/1.0 (https://example.com; user@gmail.com)" # User-agent for SPARQL API
WIKIDATA_ENDPOINT = "https://query.wikidata.org/sparql"
MAX_RETRIES = 3 # Max number of retries if query fails

INPUT_CSV = "....csv" # Input CSV file of English terms
CSV_OUTPUT_PATH = "..." # Output folder to store result files

# Auto-named output files
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M")
OUTPUT_ALL = f"terms_with_de_all_{TIMESTAMP}_final_all_2.csv"
OUTPUT_FILTERED = f"terms_with_de_filtered_{TIMESTAMP}_final_all_2.csv"


# Function to query Wikidata for Chinese labels/aliases given an English term
# Domain restriction
def get_german_terms(english_term):
    def run_query():
        # Set up the SPARQL wrapper
        sparql = SPARQLWrapper("https://query.wikidata.org/sparql")
        sparql.agent = "TextTechTranslationBot/1.0 (https://example.com; yenan0327@gmail.com)"

        # Generate surface variants to increase recall
        variants = {english_term, english_term.capitalize(), english_term.upper()}
        values_clause = " ".join([f'"{term}"@en' for term in variants])

        # Construct query
        query = f"""
SELECT DISTINCT ?item ?itemLabel ?deLabel WHERE {{
  VALUES ?label {{ {values_clause} }}
  {{
    ?item (rdfs:label|skos:altLabel) ?label.
    ?item wdt:P31 ?type.
    FILTER(?type IN (
      wd:Q4936952,   # anatomical structure
            wd:Q11201,     # anatomical structure
            wd:Q3502759,   # organ
            wd:Q20747295,  # cell type
            wd:Q28845885,  # biological entity
            wd:Q16521,     # taxon
            wd:Q37517,     # taxonomic rank 
            wd:Q7187,      # gene
            wd:Q23038290,  # developmental biology concept
            wd:Q11862829,  # age stage 
            wd:Q2692907,   # life cycle stage
            wd:Q23038290,  # developmental biology concept
            wd:Q11862829,  # stage of life
            wd:Q12136,     # disease
            wd:Q11190,     # symptom
            wd:Q169872,    # medical condition
            wd:Q20926517,  # medical term
            wd:Q84263196,  # medical concept
            wd:Q19860854,  # medical classification
            wd:Q12140,     # disorder
            wd:Q42848,     # syndrome
            wd:Q3191739,   # scientific name
            wd:Q3880920,   # clade
            wd:Q8054,      # protein 
            wd:Q16427438,  # enzyme (enzyme item on Wikidata)
            wd:Q11173      # protein domain
    ))
  }}
  UNION
  {{
    ?item (rdfs:label|skos:altLabel) ?label.
  }}
  ?item rdfs:label ?deLabel.
  FILTER(LANG(?deLabel) = "de")

  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
LIMIT 5

"""

        
        sparql.setQuery(query)
        sparql.setReturnFormat(JSON)

        # Retry up to MAX_RETRIES times in case of network errors
        for attempt in range(3):  
            try:
                return sparql.query().convert()
            except Exception as e:
                print(f"[Attempt {attempt+1}] Error querying '{english_term}': {e}")
                time.sleep(2 ** attempt) # Retry with exponential backoff
        return None


    results = run_query()

    if not results or len(results["results"]["bindings"]) == 0:
        results = run_query()


    german_terms = set()
    item_label = ""
    if results:
        for result in results["results"]["bindings"]:
            if not item_label and "itemLabel" in result:
                item_label = result["itemLabel"]["value"] # Canonical English label from Wikidata
            if "deLabel" in result:
                german_terms.add(result["deLabel"]["value"])  # German label(s)
    
    return list(german_terms), item_label

df = pd.read_csv(INPUT_CSV)
# test_df = df.head(50)

# Prepare output list
german_terms_list = []
item_label_list = []


# Main loop
for term in tqdm(df['term'].astype(str), desc="Processing terms"):
    german_terms, item_label = get_german_terms(term)

    german_terms_str = "; ".join(german_terms) if german_terms else ""
    german_terms_list.append(german_terms_str)
    item_label_list.append(item_label)

# Add new column to DataFrame
df['German term(s)'] = german_terms_list
df['Wikidata English label'] = item_label_list

# Save all results
df.to_csv(os.path.join(CSV_OUTPUT_PATH, OUTPUT_ALL), index=False)

# Save only terms with matches
df_filtered = df[df['German term(s)'].notnull() & df['German term(s)'].str.strip().ne("")]
df_filtered.to_csv(os.path.join(CSV_OUTPUT_PATH, OUTPUT_FILTERED), index=False)

print(f"Matched terms saved to: {os.path.join(CSV_OUTPUT_PATH, OUTPUT_FILTERED)}")

# Example output
print("\n Example:")
print("English term:", df['term'].iloc[-1])
print("German term(s):", df['German term(s)'].iloc[-1])
print(f"All terms saved to: {OUTPUT_ALL}")
print(f"Matched terms saved to: {OUTPUT_FILTERED}")

# TEST_OUTPUT = f"terms_test_sample_{TIMESTAMP}.csv"
# test_df.to_csv(os.path.join(CSV_OUTPUT_PATH, TEST_OUTPUT), index=False)
# print(f"Test sample (first 10 terms) saved to: {TEST_OUTPUT}")
