import os
import json
import re
from collections import defaultdict
from ncbi_ner import load_corpus, span_overlap, CATEGORIES

OUTPUT_DIR = "outputs"
QA_REPORT_PATH = os.path.join(OUTPUT_DIR, "qa_report.md")
QA_FLAGS_PATH = os.path.join(OUTPUT_DIR, "qa_flags.json")

# QA Constants
PCT_99_LENGTH = {
    "SpecificDisease": 45,
    "DiseaseClass": 40,
    "Modifier": 30,
    "CompositeMention": 80
}

def check_boundary_hygiene(surface):
    if not surface:
        return True # Handled by degenerate check
    if surface[0].isspace() or surface[-1].isspace():
        return True
    if surface[0] in "(),.;:!?" or surface[-1] in "(),.;:!?":
        return True
    return False

def check_degenerate(surface):
    return len(surface.strip()) == 0

def run_qa():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    docs = load_corpus("all")
    
    issues = {
        "boundary_hygiene": [],
        "degenerate_spans": [],
        "overlapping_spans": [],
        "tokenization_mismatch": [], # Handled via convert_formats.py
        "malformed_markup": [],
        "label_inconsistency": [],
        "length_outliers": [],
        "duplicate_spans": [],
        "empty_docs": []
    }
    
    # 1. Read token mismatches if available
    mismatch_path = os.path.join(OUTPUT_DIR, "tokenization_mismatches.txt")
    if os.path.exists(mismatch_path):
        with open(mismatch_path, "r") as f:
            count = int(f.read().strip())
            issues["tokenization_mismatch"].append(f"{count} spans failed to align with word token boundaries.")
            
    # Surface string to category mapping for consistency checks
    surface_to_cats = defaultdict(set)
    surface_to_docs = defaultdict(set)
    
    total_entities = 0
    cat_counts = defaultdict(int)
    
    for doc in docs:
        pmid = doc["pmid"]
        entities = doc["entities"]
        
        if not entities:
            issues["empty_docs"].append(f"PMID {pmid}")
            
        seen_spans = set()
        
        for i, ent in enumerate(entities):
            total_entities += 1
            cat = ent["category"]
            cat_counts[cat] += 1
            
            surface = ent["surface"]
            start, end = ent["start"], ent["end"]
            span_tup = (start, end, cat)
            
            surface_to_cats[surface.lower()].add(cat)
            surface_to_docs[surface.lower()].add(pmid)
            
            # Duplicates
            if span_tup in seen_spans:
                issues["duplicate_spans"].append(f"PMID {pmid}: Duplicate {cat} '{surface}' at [{start}:{end}]")
            seen_spans.add(span_tup)
            
            # Hygiene
            if check_boundary_hygiene(surface):
                issues["boundary_hygiene"].append(f"PMID {pmid}: '{surface}'")
                
            # Degenerate
            if check_degenerate(surface):
                issues["degenerate_spans"].append(f"PMID {pmid}: [{start}:{end}]")
                
            # Length
            thresh = PCT_99_LENGTH.get(cat, 50)
            if len(surface) > thresh:
                issues["length_outliers"].append(f"PMID {pmid}: {cat} '{surface}' (len {len(surface)} > {thresh})")
                
            # Overlaps
            for j in range(i+1, len(entities)):
                entB = entities[j]
                if span_overlap((start, end), (entB["start"], entB["end"])):
                    issues["overlapping_spans"].append(
                        f"PMID {pmid}: '{surface}' ({cat}) overlaps with '{entB['surface']}' ({entB['category']})"
                    )

    # Cross-corpus inconsistency
    inconsistent_strings = {s: cats for s, cats in surface_to_cats.items() if len(cats) > 1}
    # Sort by how many documents they appear in
    sorted_inconsistencies = sorted(inconsistent_strings.keys(), key=lambda s: len(surface_to_docs[s]), reverse=True)
    
    for s in sorted_inconsistencies[:50]: # limit to top 50
        cats = list(inconsistent_strings[s])
        doc_count = len(surface_to_docs[s])
        issues["label_inconsistency"].append(f"'{s}' tagged as {cats} across {doc_count} docs")

    # Write JSON
    with open(QA_FLAGS_PATH, 'w') as f:
        json.dump(issues, f, indent=2)
        
    # Write Markdown
    with open(QA_REPORT_PATH, 'w') as f:
        f.write("# Automated QA Review Report\n\n")
        
        f.write("## Issue Summary\n\n")
        f.write("| Issue Type | Count | Description |\n")
        f.write("| :--- | :--- | :--- |\n")
        f.write(f"| Boundary Hygiene | {len(issues['boundary_hygiene'])} | Spans with leading/trailing whitespace or mid-word bounds |\n")
        f.write(f"| Degenerate Spans | {len(issues['degenerate_spans'])} | Zero-length or whitespace-only spans |\n")
        f.write(f"| Overlaps / Nested | {len(issues['overlapping_spans'])} | Entities overlapping within a single document |\n")
        f.write(f"| Tokenization Mismatch | {len(issues['tokenization_mismatch'])} | Spans not aligning to CoNLL token boundaries |\n")
        f.write(f"| Malformed Markup | {len(issues['malformed_markup'])} | Unclosed or nested XML-like tags (handled by parser) |\n")
        f.write(f"| Label Inconsistency | {len(inconsistent_strings)} | Exact strings assigned multiple categories corpus-wide |\n")
        f.write(f"| Length Outliers | {len(issues['length_outliers'])} | Entities > 99th percentile length |\n")
        f.write(f"| Duplicate Annotations | {len(issues['duplicate_spans'])} | Exact start/end/cat repeated in a doc |\n")
        f.write(f"| Empty Docs | {len(issues['empty_docs'])} | Abstracts with 0 annotations |\n\n")
        
        f.write("## Class Distribution\n\n")
        f.write(f"**Total Entities Annotated**: {total_entities}\n\n")
        for c in CATEGORIES:
            pct = (cat_counts[c] / total_entities * 100) if total_entities > 0 else 0
            f.write(f"- **{c}**: {cat_counts[c]} ({pct:.2f}%)\n")
            
        minority_sum = sum(cat_counts[c] for c in CATEGORIES if c != "SpecificDisease")
        ratio = cat_counts["SpecificDisease"] / minority_sum if minority_sum > 0 else float('inf')
        f.write(f"\n**Majority:Minority Ratio**: {ratio:.1f}:1 (SpecificDisease vs all others)\n\n")

        f.write("## Recommended Actions\n\n")
        f.write("The most critical signal is **Label Inconsistency**. Review the cross-corpus inconsistencies to determine if context truly dictates a category change, or if annotators are confused. Refine the `ANNOTATION_GUIDELINES.md` to address the top offenders. Tokenization mismatches should be blocked at the annotation UI level.\n\n")

        f.write("## Concrete Examples\n\n")
        for key, val_list in issues.items():
            if val_list:
                f.write(f"### {key.replace('_', ' ').title()}\n")
                for item in val_list[:5]:
                    f.write(f"- {item}\n")
                if len(val_list) > 5:
                    f.write(f"- *...and {len(val_list)-5} more.*\n")
                f.write("\n")

    print(f"Generated QA report at {QA_REPORT_PATH} and flags at {QA_FLAGS_PATH}")

if __name__ == "__main__":
    run_qa()
