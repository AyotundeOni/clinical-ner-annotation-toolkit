# Clinical NER Annotation Guidelines

These guidelines define the rules for annotating disease mentions in biomedical text (e.g., PubMed abstracts) according to the NCBI Disease Corpus schema.

## 1. Class Definitions

Annotators must classify each identifiable disease mention into one of 4 strict categories.

### 1. SpecificDisease
Refers to a specific, uniquely identifiable disease or syndrome.
*   **Examples**: `colorectal cancer`, `Huntington disease`, `Duchenne muscular dystrophy`.
*   **Rule**: Must be a singular disease entity, not a broad category. Abbreviations (e.g., `HD` for Huntington disease) are also tagged as `SpecificDisease`.

### 2. DiseaseClass
Refers to a broad category or family of diseases rather than one specific condition.
*   **Examples**: `cancers`, `autoimmune diseases`, `inherited disorders`.
*   **Rule**: If the text discusses a group of diseases generally, use this tag.

### 3. Modifier
Refers to a disease mention that acts as an adjective or modifier for another noun (which itself may or may not be a disease).
*   **Examples**: `[colorectal cancer] patients`, `[Huntington disease] gene`, `[autosomal recessive] trait`.
*   **Rule**: Do not tag the trailing noun unless the whole phrase constitutes a disease. Tag only the disease modifier.

### 4. CompositeMention
Refers to a single span of text that encompasses two or more distinct diseases, usually due to coordinating conjunctions or shared head words.
*   **Examples**: `gastric and colorectal cancers`, `breast or ovarian cancer`.
*   **Rule**: Use sparingly. Do not split into two overlapping spans. Capture the entire coordinated phrase as one `CompositeMention`.

## 2. Span Boundary Rules

*   **Tight Boundaries**: Spans must NOT include leading or trailing whitespace, punctuation (unless it is internal to the disease name, like a hyphen in `X-linked`), or brackets/parentheses surrounding the disease.
*   **Word Boundaries**: Spans must start at the beginning of a word and end at the end of a word. Mid-word boundaries (e.g., tagging only `cancer` in `pre-cancerous`) are invalid.
*   **Suffixes/Headwords**: Words like `syndrome`, `disease`, `deficiency`, or `disorder` should be included in the span if they are part of the standard medical name (e.g., `Down syndrome`).
*   **Abbreviations**: If a disease is followed by its abbreviation (e.g., `Huntington disease (HD)`), tag both separately: `[Huntington disease] ([HD])`. Do not include the parentheses in the `HD` span.

## 3. QA Acceptance Thresholds

The automated QA pipeline (`src/qa_checks.py`) strictly enforces the following criteria:

1.  **Boundary Hygiene**: Any span starting or ending with a space character, or non-alphanumeric punctuation (except necessary internal hyphens), will be flagged.
2.  **Degenerate Spans**: Spans with length 0, or spanning only whitespace, are immediately rejected.
3.  **Tokenization Alignment**: When converted to CoNLL (IOB2) format, any span that does not perfectly align with whitespace/punctuation token boundaries will be flagged as a potential boundary error.
4.  **Span Length Outliers**: Spans exceeding the 99th percentile of length for their specific category will be flagged for review (to catch runaway annotations like accidentally highlighting a whole sentence).
5.  **Label Consistency**: The pipeline will scan the entire corpus and flag any exact string (e.g., "APC") that is annotated as `SpecificDisease` in one abstract but `Modifier` in another. While context can change a label, high-frequency inconsistencies indicate annotator confusion that requires guideline clarification.
