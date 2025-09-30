import csv
from collections import Counter

obo_path = "/path/to/ll_nes_bmj_moh_normalised.thesaurus_biological_entity.obo"
csv_path = "/path/to/en_term.csv"

def extract_and_count_terms_alphabetically(obo_path, csv_path):
    term_counter = Counter()

    with open(obo_path, 'r', encoding='utf-8') as f:
        in_term = False

        for line in f:
            line = line.strip()

            if line == "[Term]":
                in_term = True

            elif in_term:
                if line.startswith("name:"):
                    name = line[len("name:"):].strip()
                    term_counter[name] += 1

                elif line.startswith("synonym:"):
                    if '"' in line:
                        synonym = line.split('"')[1]
                        term_counter[synonym] += 1

                elif line == "":
                    in_term = False

    # Sort terms alphabetically (case-insensitive)
    sorted_terms = sorted(term_counter.items(), key=lambda x: x[0].lower())

    # Write to CSV
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['term', 'count'])  # Header
        for term, count in sorted_terms:
            writer.writerow([term, count])


# Example usage
extract_and_count_terms_alphabetically(obo_path, csv_path)