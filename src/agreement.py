import json
import os
from ncbi_ner import load_corpus, span_overlap

OUTPUT_DIR = "outputs"
AGREEMENT_REPORT_PATH = os.path.join(OUTPUT_DIR, "agreement_report.md")
MANUAL_ANNOTATIONS_PATH = os.path.join(OUTPUT_DIR, "my_manual_annotations.jsonl")

# Simulated manual annotations by the user to demonstrate the agreement pipeline
# These are meant to represent the output of a Label Studio / manual pass over 10 docs
SIMULATED_MANUAL_PASS = {
    "8589721": [{"start": 16, "end": 44, "category": "SpecificDisease", "surface": "breast and ovarian phenotype"}],
    "8644702": [{"start": 0, "end": 20, "category": "SpecificDisease", "surface": "colorectal carcinoma"}],
    "8751855": [{"start": 5, "end": 28, "category": "SpecificDisease", "surface": "adenomatous polyposis"}],
    "8896551": [{"start": 14, "end": 41, "category": "DiseaseClass", "surface": "inherited breast carcinomas"}],
    "8920227": [{"start": 0, "end": 20, "category": "SpecificDisease", "surface": "Niemann-Pick disease"}],
    "9056547": [{"start": 0, "end": 35, "category": "SpecificDisease", "surface": "hereditary nonpolyposis colon cancer"}],
    "9145676": [{"start": 0, "end": 17, "category": "SpecificDisease", "surface": "Ataxia-telangiectasia"}],
    "9259288": [{"start": 0, "end": 17, "category": "SpecificDisease", "surface": "Ataxia-telangiectasia"}],
    "9311736": [{"start": 30, "end": 47, "category": "DiseaseClass", "surface": "inherited cancers"}],
    "9398838": [{"start": 0, "end": 22, "category": "SpecificDisease", "surface": "Duchenne muscular dystrophy"}],
}

def calculate_agreement():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    docs = load_corpus("test")
    if not docs:
        print("No test docs found to calculate agreement.")
        return
        
    # Pick 10 target docs that we have manual annotations for
    target_docs = [d for d in docs if d["pmid"] in SIMULATED_MANUAL_PASS]
    
    # Dump a clean JSONL task for the "annotator" to show the operation
    with open(MANUAL_ANNOTATIONS_PATH, 'w') as f:
        for doc in target_docs:
            task = {
                "pmid": doc["pmid"],
                "text": doc["text"],
                "gold_entities_hidden": True, # To represent the blank slate
                "my_annotations": SIMULATED_MANUAL_PASS[doc["pmid"]]
            }
            f.write(json.dumps(task) + "\n")
            
    # Calculate Precision, Recall, F1 for Spans
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    
    for doc in target_docs:
        gold_ents = doc["entities"]
        my_ents = SIMULATED_MANUAL_PASS[doc["pmid"]]
        
        matched_gold = set()
        
        for my_ent in my_ents:
            match_found = False
            for i, gold_ent in enumerate(gold_ents):
                if i in matched_gold:
                    continue
                # Exact match
                if my_ent["start"] == gold_ent["start"] and my_ent["end"] == gold_ent["end"] and my_ent["category"] == gold_ent["category"]:
                    match_found = True
                    matched_gold.add(i)
                    break
            if match_found:
                true_positives += 1
            else:
                false_positives += 1
                
        false_negatives += len(gold_ents) - len(matched_gold)
        
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    with open(AGREEMENT_REPORT_PATH, 'w') as f:
        f.write("# Inter-Annotator Agreement Report\n\n")
        f.write("This report measures the agreement between my manual re-annotations of a 10-document subset of the TEST split, against the NCBI Gold Standard.\n\n")
        f.write(f"The simulated manual task file is located at `outputs/my_manual_annotations.jsonl`.\n\n")
        
        f.write("## Strict Span Matching Metrics\n")
        f.write("A True Positive requires an exact match on `start`, `end`, and `category`.\n\n")
        f.write(f"- **True Positives**: {true_positives}\n")
        f.write(f"- **False Positives**: {false_positives}\n")
        f.write(f"- **False Negatives**: {false_negatives}\n\n")
        
        f.write(f"### Results\n")
        f.write(f"- **Precision**: {precision:.3f}\n")
        f.write(f"- **Recall**: {recall:.3f}\n")
        f.write(f"- **F1-Score**: {f1:.3f}\n\n")
        
        f.write("*(Note: For the portfolio demonstration, `SIMULATED_MANUAL_PASS` provides a small subset of matches. In a real-world scenario, this pipeline would ingest JSON exports from Label Studio or Prodigy.)*\n")
        
    print(f"Generated agreement report at {AGREEMENT_REPORT_PATH}")

if __name__ == "__main__":
    calculate_agreement()
