import os
import json
import argparse
import re
from ncbi_ner import load_corpus

OUTPUT_DIR = "outputs"

def tokenize(text):
    """
    Simple whitespace + punctuation tokenizer.
    Yields (token, start_char, end_char).
    """
    for match in re.finditer(r'\w+|[^\w\s]', text):
        yield match.group(0), match.start(), match.end()

def check_span_alignment(start, end, tokens_info):
    """
    Checks if a span [start, end] perfectly aligns with token boundaries.
    """
    start_aligned = any(t[1] == start for t in tokens_info)
    end_aligned = any(t[2] == end for t in tokens_info)
    return start_aligned and end_aligned

def export_conll(documents):
    out_dir = os.path.join(OUTPUT_DIR, "conll")
    os.makedirs(out_dir, exist_ok=True)
    
    mismatch_count = 0
    total_spans = 0
    
    # Group by split
    splits = {"train": [], "dev": [], "test": []}
    for doc in documents:
        splits[doc["split"]].append(doc)
        
    for split_name, docs in splits.items():
        if not docs:
            continue
            
        out_path = os.path.join(out_dir, f"{split_name}.conll")
        with open(out_path, 'w', encoding='utf-8') as f:
            for doc in docs:
                text = doc["text"]
                entities = doc["entities"]
                
                # Sort entities by start
                entities = sorted(entities, key=lambda e: e["start"])
                
                # Tokenize
                tokens_info = list(tokenize(text))
                
                # Check alignments
                for ent in entities:
                    total_spans += 1
                    if not check_span_alignment(ent["start"], ent["end"], tokens_info):
                        mismatch_count += 1
                        
                # Simple IOB tagger (handles non-overlapping best)
                for token, t_start, t_end in tokens_info:
                    label = "O"
                    for ent in entities:
                        if t_start >= ent["start"] and t_end <= ent["end"]:
                            if t_start == ent["start"]:
                                label = f"B-{ent['category']}"
                            else:
                                label = f"I-{ent['category']}"
                            break
                    f.write(f"{token}\t{label}\n")
                f.write("\n") # Blank line between docs
                
    return mismatch_count, total_spans

def export_spacy(documents):
    out_dir = os.path.join(OUTPUT_DIR, "spacy")
    os.makedirs(out_dir, exist_ok=True)
    
    splits = {"train": [], "dev": [], "test": []}
    for doc in documents:
        splits[doc["split"]].append(doc)
        
    for split_name, docs in splits.items():
        if not docs:
            continue
        out_path = os.path.join(out_dir, f"{split_name}.jsonl")
        with open(out_path, 'w', encoding='utf-8') as f:
            for doc in docs:
                spacy_ents = [[e["start"], e["end"], e["category"]] for e in doc["entities"]]
                spacy_doc = {
                    "text": doc["text"],
                    "entities": spacy_ents
                }
                f.write(json.dumps(spacy_doc) + "\n")

def export_json(documents):
    out_dir = os.path.join(OUTPUT_DIR, "json")
    os.makedirs(out_dir, exist_ok=True)
    
    splits = {"train": [], "dev": [], "test": []}
    for doc in documents:
        splits[doc["split"]].append(doc)
        
    for split_name, docs in splits.items():
        if not docs:
            continue
        out_path = os.path.join(out_dir, f"{split_name}.json")
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(docs, f, indent=2)

def main():
    parser = argparse.ArgumentParser(description="Convert NCBI NER annotations to common formats")
    parser.add_argument("--to", choices=["conll", "spacy", "json", "all"], required=True, help="Target format")
    args = parser.parse_args()
    
    documents = load_corpus("all")
    if not documents:
        print("No documents found. Please run download_data.py first.")
        return
        
    if args.to in ["conll", "all"]:
        mismatches, total = export_conll(documents)
        print(f"Exported CoNLL format. Detected {mismatches}/{total} spans with tokenization mismatches.")
        # Save mismatch count for QA
        with open(os.path.join(OUTPUT_DIR, "tokenization_mismatches.txt"), "w") as f:
            f.write(str(mismatches))
            
    if args.to in ["spacy", "all"]:
        export_spacy(documents)
        print("Exported spaCy JSONL format.")
        
    if args.to in ["json", "all"]:
        export_json(documents)
        print("Exported Clean Span JSON format.")

if __name__ == "__main__":
    main()
