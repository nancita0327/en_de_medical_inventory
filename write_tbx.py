import pandas as pd
import xml.etree.ElementTree as ET

# Convert cell values to clean strings
def safe_text(val):
    return "" if pd.isna(val) or val is None else str(val).strip()

# Main function to convert a CSV file to TBX format
def csv_to_tbx(csv_path, output_path="output.tbx"):
    df = pd.read_csv(csv_path)

    # TBX namespaces and schema configuration
    NS = "urn:iso:std:iso:30042:ed-2"
    NS_XSI = "http://www.w3.org/2001/XMLSchema-instance"
    SCHEMA_LOCATION = "urn:iso:std:iso:30042:ed-2 https://raw.githubusercontent.com/tbx-standard/tbx-schema/master/tbxBasic.xsd"

    # Register namespaces for clean XML output
    ET.register_namespace('', NS)
    ET.register_namespace('xsi', NS_XSI)

    # Root <tbx> element with metadata
    tbx = ET.Element("tbx", {
        "xmlns": NS,
        "xmlns:xsi": NS_XSI,
        "xsi:schemaLocation": SCHEMA_LOCATION,
        "type": "TBX-Basic",
        "lang": "en"  
    })

    ET.SubElement(tbx, "tbxHeader")

    text = ET.SubElement(tbx, "text")
    body = ET.SubElement(text, "body")
    
    # Iterate over each row in the CSV
    for _, row in df.iterrows():
        entry_id = safe_text(row.get("id"))
        if not entry_id:
            continue

        term_entry = ET.SubElement(body, "termEntry", {"id": entry_id})

        subset = safe_text(row.get("subset"))
        if subset:
            ET.SubElement(term_entry, "descrip", {"type": "subset"}).text = subset

        for ref in safe_text(row.get("xref")).split(";"):
            ref = ref.strip()
            if ref:
                ET.SubElement(term_entry, "descrip", {"type": "xref"}).text = ref

        main_en = safe_text(row.get("name"))
        synonyms_en = [safe_text(row.get(f"synonym_{i}")) for i in range(1, 21) if safe_text(row.get(f"synonym_{i}"))]

        if main_en or synonyms_en:
            lang_en = ET.SubElement(term_entry, "langSet", {"lang": "en"})

	    # Add main English term
            if main_en:
                tig_main = ET.SubElement(lang_en, "tig")
                ET.SubElement(tig_main, "term").text = main_en

	    # Add English synonyms with reference to main term
            for syn in synonyms_en:
                tig = ET.SubElement(lang_en, "tig")
                ET.SubElement(tig, "term").text = syn
                ET.SubElement(tig, "termNote", {"type": "synonymOf"}).text = main_en

	# German terms
        main_de = safe_text(row.get("german_name"))
        synonyms_de = [
            (safe_text(row.get(f"synonym_{i}_de")), safe_text(row.get(f"synonym_{i}")))
            for i in range(1, 21)
            if safe_text(row.get(f"synonym_{i}_de"))
        ]

        if main_de or synonyms_de:
            lang_de = ET.SubElement(term_entry, "langSet", {"lang": "de"})

	    # Add main German term
            if main_de:
                tig_main = ET.SubElement(lang_de, "tig")
                ET.SubElement(tig_main, "term").text = main_de
                ET.SubElement(tig_main, "termNote", {"type": "equivalentOf"}).text = main_en

	    # Add German synonyms with reference to corresponding English synonyms or main_en
            for syn_de, syn_en in synonyms_de:
                tig = ET.SubElement(lang_de, "tig")
                ET.SubElement(tig, "term").text = syn_de
                ET.SubElement(tig, "termNote", {"type": "equivalentOf"}).text = syn_en or main_en

    # Write the TBX XML structure to a file
    tree = ET.ElementTree(tbx)
    tree.write(output_path, encoding="utf-8", xml_declaration=True)
    
 if __name__ == "__main__":
    csv_to_tbx("/path/to/csv", "/path/to/tbx")
    
print("Written to TBX")
print("Now check validation of the TBX")
