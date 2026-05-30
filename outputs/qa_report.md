# Automated QA Review Report

## Issue Summary

| Issue Type | Count | Description |
| :--- | :--- | :--- |
| Boundary Hygiene | 21 | Spans with leading/trailing whitespace or mid-word bounds |
| Degenerate Spans | 0 | Zero-length or whitespace-only spans |
| Overlaps / Nested | 0 | Entities overlapping within a single document |
| Tokenization Mismatch | 1 | Spans not aligning to CoNLL token boundaries |
| Malformed Markup | 0 | Unclosed or nested XML-like tags (handled by parser) |
| Label Inconsistency | 270 | Exact strings assigned multiple categories corpus-wide |
| Length Outliers | 180 | Entities > 99th percentile length |
| Duplicate Annotations | 0 | Exact start/end/cat repeated in a doc |
| Empty Docs | 1 | Abstracts with 0 annotations |

## Class Distribution

**Total Entities Annotated**: 6885

- **DiseaseClass**: 1028 (14.93%)
- **Modifier**: 1771 (25.72%)
- **CompositeMention**: 173 (2.51%)
- **SpecificDisease**: 3913 (56.83%)

**Majority:Minority Ratio**: 1.3:1 (SpecificDisease vs all others)

## Recommended Actions

The most critical signal is **Label Inconsistency**. Review the cross-corpus inconsistencies to determine if context truly dictates a category change, or if annotators are confused. Refine the `ANNOTATION_GUIDELINES.md` to address the top offenders. Tokenization mismatches should be blocked at the annotation UI level.

## Concrete Examples

### Boundary Hygiene
- PMID 10192393: 'pilomatricomas '
- PMID 10441329: 'Wilson disease ,'
- PMID 10441573: 'cancer '
- PMID 10958786: 'Colorectal Cancer '
- PMID 1380672: 'genetic disorders '
- *...and 16 more.*

### Tokenization Mismatch
- 18 spans failed to align with word token boundaries.

### Label Inconsistency
- 'tumor' tagged as ['DiseaseClass', 'Modifier'] across 44 docs
- 'cancer' tagged as ['DiseaseClass', 'Modifier', 'SpecificDisease'] across 42 docs
- 'breast cancer' tagged as ['Modifier', 'CompositeMention', 'SpecificDisease'] across 41 docs
- 'myotonic dystrophy' tagged as ['Modifier', 'SpecificDisease'] across 41 docs
- 'dm' tagged as ['Modifier', 'SpecificDisease'] across 39 docs
- *...and 45 more.*

### Length Outliers
- PMID 10021369: Modifier 'adenomatous polyposis coli tumour' (len 33 > 30)
- PMID 10021369: Modifier 'adenomatous polyposis coli ( APC ) tumour' (len 41 > 30)
- PMID 100562: SpecificDisease 'Familial deficiency of the seventh component of complement' (len 58 > 45)
- PMID 10071185: SpecificDisease 'Dihydropyrimidine dehydrogenase ( DPD ) deficiency' (len 50 > 45)
- PMID 10071193: Modifier 'Borjeson-Forssman-Lehmann syndrome' (len 34 > 30)
- *...and 175 more.*

### Empty Docs
- PMID 10208645

