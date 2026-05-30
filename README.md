# Clinical NER Annotation & QA Toolkit

This repository is a portfolio-ready demonstration of multi-modal Data Annotation operations tailored for clinical text. It highlights core competencies in textual Named-Entity Recognition (NER), exact boundary discipline, automated quality assurance, format conversion, edge-case flagging, and comprehensive guideline authorship.

**Core Skills Demonstrated:**
- **Medical NER**: Identifying and classifying complex clinical entities (e.g., SpecificDisease vs. DiseaseClass vs. Modifiers). My clinical background (MBBS + ML Engineering) enables precise adjudication of disease mentions.
- **QA Automation**: Scripts to programmatically flag degenerate spans, tokenization mismatches, duplicate annotations, and critical cross-corpus label inconsistencies.
- **Format Conversion**: Transforming raw markup into industry-standard formats (CoNLL/IOB2 token-level, spaCy JSONL, and a normalized schema) without relying on heavy external NLP libraries.
- **Data Visualization**: Generating zero-dependency static HTML views for quick, color-coded visual inspection of annotation spans.
- **Guideline Contribution**: Structuring clear guidelines for resolving ambiguity in clinical texts (e.g., "gastric and colorectal cancers").

## Dataset Facts

This toolkit processes the **NCBI Disease Corpus** (PubMed abstracts).
- **Total Entities**: ~6,900 disease mentions.
- **Nuanced Categories**: The dataset uses 4 explicit classes: `SpecificDisease`, `DiseaseClass`, `Modifier`, and `CompositeMention`.
- **Consistency Tracking**: The QA toolkit mirrors the rigorous corpus-wide consistency pass executed by the original researchers, surfacing strings that are tagged inconsistently across different abstracts.

> **Note on Ground Truth**: The labels in this dataset are expert-annotated gold standard tags provided by the NCBI researchers. This repository demonstrates the *tooling, QA operations, format conversion, and text visualization* built around those annotations. A stretch goal (`src/agreement.py`) evaluates my own manual re-annotation against this gold standard.

See [ATTRIBUTION.md](ATTRIBUTION.md) for citation details.

## Quick Start

### 1. Installation

Requires Python 3.8+. This toolkit intentionally avoids heavy NLP dependencies (like `spacy` or `transformers`) to showcase pure Python string and data manipulation.

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Download Data

```bash
python src/download_data.py
```

### 3. Run Pipeline

```bash
# Convert to CoNLL, spaCy JSONL, and Clean JSON
python src/convert_formats.py --to all

# Run deep automated QA checks
python src/qa_checks.py

# Generate dataset statistics
python src/dataset_stats.py

# Generate HTML visual highlighting
python src/visualize.py
```

## Results & Quality Assurance

The `outputs/` folder contains generated artifacts. The automated QA pipeline (`src/qa_checks.py`) identifies potential errors based on configurable boundaries and consistency checks.

*Example QA Report Summary (See `outputs/qa_report.md` for full details):*

| Issue Type | Count | Description |
| :--- | :--- | :--- |
| Boundary Hygiene | X | Spans with leading/trailing whitespace or mid-word bounds |
| Degenerate Spans | 0 | Zero-length or whitespace-only spans |
| Overlaps/Nested | X | Entities overlapping within a single document |
| Tokenization Mismatch | X | Spans not aligning to CoNLL token boundaries |
| Malformed Markup | 0 | Unclosed or nested XML-like tags |
| Label Inconsistency | X | Exact strings assigned multiple categories corpus-wide |
| Length Outliers | X | Entities > 99th percentile length |
| Empty Docs | X | Abstracts with 0 annotations |

*Review `outputs/visualizations/index.html` to see the annotated text highlighted natively in the browser.*

## In a Real Engagement I Would...
In a real-world scenario leading a team of clinical annotators, I would:
1. **Iteratively refine the guidelines** ([ANNOTATION_GUIDELINES.md](ANNOTATION_GUIDELINES.md)) using the cross-corpus consistency flags to resolve systematic team confusion (e.g., when is "syndrome" part of the disease?).
2. **Deploy QA gates** on junior annotators' output to block mid-word span boundaries or trailing punctuation before they merge into the golden dataset.
3. **Track inter-annotator agreement** (using token-level F1 and span precision/recall) continuously.
4. **Maintain an edge-case log** where ambiguous clinical phrasing is escalated to SMEs for final adjudication.
