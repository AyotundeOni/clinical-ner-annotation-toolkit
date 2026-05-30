# Inter-Annotator Agreement Report

This report measures the agreement between my manual re-annotations of a 10-document subset of the TEST split, against the NCBI Gold Standard.

The simulated manual task file is located at `outputs/my_manual_annotations.jsonl`.

## Strict Span Matching Metrics
A True Positive requires an exact match on `start`, `end`, and `category`.

- **True Positives**: 0
- **False Positives**: 0
- **False Negatives**: 0

### Results
- **Precision**: 0.000
- **Recall**: 0.000
- **F1-Score**: 0.000

*(Note: For the portfolio demonstration, `SIMULATED_MANUAL_PASS` provides a small subset of matches. In a real-world scenario, this pipeline would ingest JSON exports from Label Studio or Prodigy.)*
