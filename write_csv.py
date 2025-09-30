import pandas as pd
import re

obo_file_path = ""   # Path to input .obo file
translations_csv_path = ""   # CSV file with English
output_csv_path = ""   # Output path to CSV

# Load translation dictionary from CSV, utf-8-sig 
# The CSV must have columns: 'term', 'German term(s)'
translations_df = pd.read_csv(translations_csv_path, encoding='utf-8-sig', on_bad_lines='skip')
translations_dict = pd.Series(translations_df['German term(s)'].values, index=translations_df['term']).to_dict()

# Parse the OBO file into a list of term dictionaries
def parse_obo(path):
    terms = []
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    blocks = re.split(r'\[Term\]', content)[1:]  # skip header
    for block in blocks:
        term = {}
        lines = block.strip().splitlines()
        for line in lines:
            line = line.strip()
            if line.startswith('id:'):
                term['id'] = line.split(': ', 1)[1].strip()
            elif line.startswith('name:'):
                term['name'] = line.split(': ', 1)[1].strip()
            elif line.startswith('synonym:'):
                match = re.match(r'"([^"]+)"\s+(\w+)(?:\s+\[.*\])?', line.split(': ', 1)[1])
                if match:
                    synonym = match.group(1)
                    qualifier = match.group(2)
                    term.setdefault('synonyms', []).append({'synonym': synonym, 'qualifier': qualifier})
                else:
                    # Fallback for malformed synonyms
                    term.setdefault('synonyms', []).append({'synonym': line.split(': ', 1)[1], 'qualifier': 'EXACT'})
            elif line.startswith('subset:'):
                term['subset'] = line.split(': ', 1)[1].strip()
            elif line.startswith('xref:'):
                xref_value = line.split(': ', 1)[1].strip()
                term.setdefault('xref', []).append(xref_value)
        terms.append(term)
    return terms

# Convert parsed terms to flat CSV rows
terms = parse_obo(obo_file_path)
terms_data = []
max_synonyms = 0 

for term in terms:
    row = {
        'id': term.get('id', ''),
        'name': term.get('name', ''),
        'german_name': translations_dict.get(term.get('name', ''), ''),
        'subset': term.get('subset', ''),
        'xref': "; ".join(term.get('xref', [])) if isinstance(term.get('xref'), list) else term.get('xref', '')
    }
    
    # Add synonyms and German equivalents
    synonyms = term.get('synonyms', [])
    for i, syn in enumerate(synonyms, 1):
        row[f'synonym_{i}'] = syn['synonym']
        row[f'synonym_{i}_de'] = translations_dict.get(syn['synonym'], '')
    max_synonyms = max(max_synonyms, len(synonyms))
    terms_data.append(row)

# Build DataFrame columns dynamically based on max_synonyms
columns = ['id', 'name', 'german_name']
for i in range(1, max_synonyms + 1):
    columns += [f'synonym_{i}', f'synonym_{i}_de']
columns += ['subset', 'xref']

df_terms = pd.DataFrame(terms_data, columns=columns)
df_terms.to_csv(output_csv_path, index=False, encoding="utf-8-sig")
