import os
import re

DATA_DIR = "data/raw"
CATEGORIES = {"SpecificDisease", "DiseaseClass", "CompositeMention", "Modifier"}

# Regex to match <category="X">text</category>
TAG_REGEX = re.compile(r'<category="([^"]+)">([^<]+)</category>')

def span_overlap(spanA, spanB):
    """
    Checks if two spans [startA, endA] and [startB, endB] overlap.
    Returns True if they overlap, False otherwise.
    """
    startA, endA = spanA
    startB, endB = spanB
    return max(startA, startB) < min(endA, endB)

def parse_inline_tags(text, pmid, passage_type):
    """
    Strips inline tags and records character offsets of the clean text.
    Returns (clean_text, list of entity dicts).
    """
    clean_text = ""
    entities = []
    current_pos = 0
    
    # Find all matches
    for match in TAG_REGEX.finditer(text):
        category = match.group(1)
        surface = match.group(2)
        
        # Add the text before the tag
        clean_text += text[current_pos:match.start()]
        
        # The entity start in the clean text is the current length
        ent_start = len(clean_text)
        clean_text += surface
        ent_end = len(clean_text)
        
        entities.append({
            "start": ent_start,
            "end": ent_end,
            "surface": surface,
            "category": category,
            "passage": passage_type
        })
        
        current_pos = match.end()
        
    # Add remaining text
    clean_text += text[current_pos:]
    
    return clean_text, entities

def load_corpus(split="all"):
    """
    Parses the NCBI Disease Corpus.
    split can be 'train', 'dev', 'test', or 'all'.
    Returns a list of documents:
    [{'pmid': str, 'text': str, 'entities': [{...}]}]
    """
    file_map = {
        "train": "NCBI_corpus_training.txt",
        "dev": "NCBI_corpus_development.txt",
        "test": "NCBI_corpus_testing.txt"
    }
    
    splits_to_load = ["train", "dev", "test"] if split == "all" else [split]
    documents = []
    
    for s in splits_to_load:
        filepath = os.path.join(DATA_DIR, file_map[s])
        if not os.path.exists(filepath):
            continue
            
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                    
                parts = line.split('\t')
                if len(parts) != 3:
                    continue
                    
                pmid, title, abstract = parts
                
                clean_title, title_ents = parse_inline_tags(title, pmid, "title")
                clean_abstract, abstract_ents = parse_inline_tags(abstract, pmid, "abstract")
                
                # Combine title and abstract with a space
                full_text = clean_title + " " + clean_abstract
                
                # Adjust abstract entity offsets
                offset_shift = len(clean_title) + 1 # +1 for the space
                for ent in abstract_ents:
                    ent["start"] += offset_shift
                    ent["end"] += offset_shift
                    
                all_ents = title_ents + abstract_ents
                
                # Validate categories
                for ent in all_ents:
                    if ent["category"] not in CATEGORIES:
                        ent["category_invalid"] = True
                
                documents.append({
                    "pmid": pmid,
                    "text": full_text,
                    "entities": all_ents,
                    "split": s
                })
                
    return documents
