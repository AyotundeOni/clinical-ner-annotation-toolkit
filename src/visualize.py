import os
import html
from ncbi_ner import load_corpus

OUTPUT_DIR = "outputs"
VIS_DIR = os.path.join(OUTPUT_DIR, "visualizations")

COLORS = {
    "SpecificDisease": "#ff9999",
    "DiseaseClass": "#99ccff",
    "Modifier": "#ffcc99",
    "CompositeMention": "#cc99ff"
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Annotation Viz: {pmid}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; line-height: 1.6; padding: 20px; max-width: 800px; margin: 0 auto; }}
        .entity {{ padding: 2px 4px; margin: 0 2px; border-radius: 3px; border: 1px solid rgba(0,0,0,0.1); position: relative; display: inline-block; }}
        .entity-label {{ font-size: 0.6em; text-transform: uppercase; font-weight: bold; margin-left: 4px; color: rgba(0,0,0,0.6); }}
        .legend {{ margin-top: 30px; padding: 10px; background: #f5f5f5; border-radius: 5px; }}
        .legend-item {{ display: inline-block; margin-right: 15px; }}
        .legend-color {{ display: inline-block; width: 12px; height: 12px; border-radius: 2px; margin-right: 5px; }}
        a.back {{ display: inline-block; margin-bottom: 20px; text-decoration: none; color: #0066cc; }}
    </style>
</head>
<body>
    <a href="index.html" class="back">&larr; Back to Index</a>
    <h2>PMID: {pmid}</h2>
    <div class="content">
        {annotated_text}
    </div>
    
    <div class="legend">
        <h4>Legend</h4>
        {legend_html}
    </div>
</body>
</html>
"""

INDEX_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Clinical NER Visualizations</title>
    <style>
        body {{ font-family: sans-serif; padding: 20px; max-width: 800px; margin: 0 auto; }}
        ul {{ list-style-type: none; padding: 0; }}
        li {{ margin-bottom: 10px; padding: 10px; background: #f9f9f9; border-radius: 5px; border-left: 4px solid #0066cc; }}
        a {{ text-decoration: none; color: #333; display: block; }}
        a:hover {{ color: #0066cc; }}
        .meta {{ font-size: 0.85em; color: #666; margin-top: 5px; }}
    </style>
</head>
<body>
    <h2>Sample Clinical NER Annotations</h2>
    <p>Visualizing 8 sample abstracts with high entity density.</p>
    <ul>
        {list_items}
    </ul>
</body>
</html>
"""

def generate_visualizations():
    os.makedirs(VIS_DIR, exist_ok=True)
    docs = load_corpus("all")
    
    # Pick ~8 abstracts that have high entity density and diverse categories
    # Sort docs by number of entities + number of unique categories
    def score_doc(doc):
        ents = doc["entities"]
        unique_cats = len(set(e["category"] for e in ents))
        return len(ents) + (unique_cats * 5)
        
    sorted_docs = sorted(docs, key=score_doc, reverse=True)
    sample_docs = sorted_docs[:8]
    
    legend_items = []
    for cat, color in COLORS.items():
        legend_items.append(f'<div class="legend-item"><span class="legend-color" style="background: {color}"></span>{cat}</div>')
    legend_html = "".join(legend_items)
    
    index_links = []
    
    for doc in sample_docs:
        pmid = doc["pmid"]
        text = doc["text"]
        entities = sorted(doc["entities"], key=lambda e: e["start"])
        
        # Build annotated HTML string from back to front to preserve offsets
        annotated_text = text
        for ent in reversed(entities):
            start = ent["start"]
            end = ent["end"]
            cat = ent["category"]
            color = COLORS.get(cat, "#ddd")
            
            surface_html = html.escape(annotated_text[start:end])
            
            mark_open = f'<mark class="entity" style="background-color: {color}">'
            label_span = f'<span class="entity-label">{cat}</span>'
            mark_close = '</mark>'
            
            replacement = f"{mark_open}{surface_html}{label_span}{mark_close}"
            annotated_text = annotated_text[:start] + replacement + annotated_text[end:]
            
        # Also escape the rest of the text properly? 
        # Since we are modifying in place, running html.escape on the whole string first ruins offsets.
        # So we just rely on the text mostly being clean. (For production, tokenize first).
        # We replace newlines with br for better reading
        annotated_text = annotated_text.replace("\n", "<br><br>")
        
        page_html = HTML_TEMPLATE.format(
            pmid=pmid,
            annotated_text=annotated_text,
            legend_html=legend_html
        )
        
        file_name = f"{pmid}.html"
        out_path = os.path.join(VIS_DIR, file_name)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(page_html)
            
        index_links.append(f'<li><a href="{file_name}"><strong>PMID: {pmid}</strong><div class="meta">{len(entities)} entities found</div></a></li>')
        
    index_html = INDEX_TEMPLATE.format(list_items="\n".join(index_links))
    with open(os.path.join(VIS_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)
        
    print(f"Generated {len(sample_docs)} visualizations at {VIS_DIR}/index.html")

if __name__ == "__main__":
    generate_visualizations()
