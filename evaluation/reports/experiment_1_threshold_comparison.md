# Experiment 1 — Similarity Threshold Comparison

- Generated: 2026-12-22T17:53:04.236839+00:00
- Dataset cases: 40
- Answerable cases: 32
- Top-K: 5
- Thresholds: 0.35, 0.4, 0.45
- Approved documents: 10, 11, 12, 13, 14
- Answer generation: not used
- Production configuration: unchanged

## Results

| Threshold | Raw Hit Rate | Raw Precision | Raw Recall | Raw MRR | Gated Hit Rate | Gated Precision | Gated Recall | Gated MRR | Answerable Coverage | Mean Latency (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.35 | 0.8438 | 0.2625 | 0.7812 | 0.6557 | 0.7812 | 0.2375 | 0.7188 | 0.6182 | 0.9375 | 79.840 |
| 0.40 | 0.8438 | 0.2625 | 0.7812 | 0.6557 | 0.7188 | 0.2125 | 0.6562 | 0.5807 | 0.9062 | 60.495 |
| 0.45 | 0.8438 | 0.2625 | 0.7812 | 0.6557 | 0.5938 | 0.1813 | 0.5625 | 0.5260 | 0.8750 | 60.817 |

## Comparison with baseline threshold 0.40

### Threshold 0.35
- Gated Hit Rate change versus 0.40: +0.0624
- Gated Precision change versus 0.40: +0.0250
- Gated Evidence Recall change versus 0.40: +0.0626
- Gated MRR change versus 0.40: +0.0375
- Answerable coverage change versus 0.40: +0.0312

### Threshold 0.45
- Gated Hit Rate change versus 0.40: -0.1250
- Gated Precision change versus 0.40: -0.0312
- Gated Evidence Recall change versus 0.40: -0.0937
- Gated MRR change versus 0.40: -0.0547
- Answerable coverage change versus 0.40: -0.0312

## Interpretation

- Raw ranking metrics should remain the same across thresholds when the underlying candidate ranking is unchanged.
- Threshold-gated metrics and coverage show the effect of filtering evidence before answer generation.
- Latency is retrieval-only and excludes answer generation.
- Select a threshold only after considering evidence quality alongside answerable-case coverage.

## Limitations

- This experiment evaluates retrieval, not generated answer quality.
- It does not establish that a higher threshold reduces hallucinations.
- Results apply to this dataset, approved documents, and current index.
