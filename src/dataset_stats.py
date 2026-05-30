import json
import os
import statistics
from collections import defaultdict
from ncbi_ner import load_corpus, CATEGORIES

OUTPUT_DIR = "outputs"
STATS_REPORT_PATH = os.path.join(OUTPUT_DIR, "dataset_stats.md")
STATS_JSON_PATH = os.path.join(OUTPUT_DIR, "dataset_stats.json")

def generate_stats():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    docs = load_corpus("all")
    
    total_docs = len(docs)
    docs_per_split = defaultdict(int)
    mentions_per_doc = []
    
    cat_counts = defaultdict(int)
    cat_lengths = defaultdict(list)
    unique_surfaces = set()
    
    total_mentions = 0
    
    for doc in docs:
        docs_per_split[doc["split"]] += 1
        entities = doc["entities"]
        mentions_per_doc.append(len(entities))
        
        for ent in entities:
            total_mentions += 1
            cat = ent["category"]
            surface = ent["surface"]
            
            cat_counts[cat] += 1
            cat_lengths[cat].append(len(surface))
            unique_surfaces.add(surface.lower())
            
    stats_dict = {
        "dataset_size": {
            "total_documents": total_docs,
            "train_documents": docs_per_split.get("train", 0),
            "dev_documents": docs_per_split.get("dev", 0),
            "test_documents": docs_per_split.get("test", 0),
            "total_mentions": total_mentions,
            "unique_disease_strings": len(unique_surfaces)
        },
        "mentions_per_document": {
            "min": int(min(mentions_per_doc)) if mentions_per_doc else 0,
            "max": int(max(mentions_per_doc)) if mentions_per_doc else 0,
            "mean": round(float(statistics.mean(mentions_per_doc)), 2) if mentions_per_doc else 0,
            "median": round(float(statistics.median(mentions_per_doc)), 2) if mentions_per_doc else 0
        },
        "class_distribution": {},
        "span_length_stats_chars": {}
    }
    
    for c in CATEGORIES:
        count = cat_counts[c]
        pct = (count / total_mentions * 100) if total_mentions else 0
        stats_dict["class_distribution"][c] = {"count": count, "percentage": round(pct, 2)}
        
        lengths = cat_lengths[c]
        if lengths:
            stats_dict["span_length_stats_chars"][c] = {
                "min": int(min(lengths)),
                "max": int(max(lengths)),
                "mean": round(float(statistics.mean(lengths)), 2),
                "median": round(float(statistics.median(lengths)), 2)
            }
            
    with open(STATS_JSON_PATH, 'w') as f:
        json.dump(stats_dict, f, indent=2)
        
    with open(STATS_REPORT_PATH, 'w') as f:
        f.write("# NCBI Disease Corpus Statistics\n\n")
        
        f.write("## Overview\n")
        f.write(f"- **Total Documents**: {total_docs} ({stats_dict['dataset_size']['train_documents']} train, {stats_dict['dataset_size']['dev_documents']} dev, {stats_dict['dataset_size']['test_documents']} test)\n")
        f.write(f"- **Total Mentions**: {total_mentions}\n")
        f.write(f"- **Unique Surface Strings**: {len(unique_surfaces)}\n\n")
        
        f.write("## Mentions Per Document\n")
        f.write(f"- **Min**: {stats_dict['mentions_per_document']['min']}\n")
        f.write(f"- **Max**: {stats_dict['mentions_per_document']['max']}\n")
        f.write(f"- **Mean**: {stats_dict['mentions_per_document']['mean']}\n")
        f.write(f"- **Median**: {stats_dict['mentions_per_document']['median']}\n\n")
        
        f.write("## Class Distribution\n")
        f.write("| Class | Count | % |\n")
        f.write("| :--- | :--- | :--- |\n")
        for c in CATEGORIES:
            d = stats_dict["class_distribution"][c]
            f.write(f"| {c} | {d['count']} | {d['percentage']}% |\n")
            
        f.write("\n## Span Length Summary (Characters)\n")
        f.write("| Class | Min | Mean | Median | Max |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- |\n")
        for c in CATEGORIES:
            if c in stats_dict["span_length_stats_chars"]:
                d = stats_dict["span_length_stats_chars"][c]
                f.write(f"| {c} | {d['min']} | {d['mean']} | {d['median']} | {d['max']} |\n")
            else:
                f.write(f"| {c} | N/A | N/A | N/A | N/A |\n")
                
    print(f"Generated stats at {STATS_REPORT_PATH} and {STATS_JSON_PATH}")

if __name__ == "__main__":
    generate_stats()
