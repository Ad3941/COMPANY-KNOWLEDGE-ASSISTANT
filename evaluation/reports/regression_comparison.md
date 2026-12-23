# Regression Comparison Report

- Generated: 2026-12-23T11:29:16.602306+00:00
- Baseline run: `f8bb505e-5c2a-447f-b487-9db6f699bafe`
- Latest run: `f0fd91b4-97ff-4e0d-8237-ebe1235f5c18`
- Cases compared: 40

## Aggregate metric comparison

| Metric | Baseline | Latest | Change |
|---|---:|---:|---:|
| Overall answer pass rate | 0.75 | 0.725 | -0.0250 |
| Abstention accuracy | 1.0 | 1.0 | +0.0000 |
| Clarification accuracy | 0.3333 | 0.3333 | +0.0000 |
| Citation pass rate | 0.975 | 0.975 | +0.0000 |
| Hallucination rate | 0.0 | 0.0 | +0.0000 |
| Evaluation coverage | 1.0 | 1.0 | +0.0000 |

## Judge average scores

| Score | Baseline | Latest | Change |
|---|---:|---:|---:|
| Correctness | 0.795 | 0.8075 | +0.0125 |
| Relevance | 0.9 | 0.8925 | -0.0075 |
| Faithfulness | 1.0 | 1.0 | +0.0000 |
| Hallucination | 0.0 | 0.0 | +0.0000 |

## Case-level comparison

- Regressions: **1**
- Improvements: **0**
- Stable passing cases: 29
- Stable failing cases: 10
- Citation regressions: 0
- New hallucinations: 0
- Retrieval hit regressions: 0

### Regressed cases

- **GOLD-024** — classification: `JUDGE_SCORE_ONLY_REVIEW`; baseline failure type: None; latest failure type: None.
  - Judge-score review: correctness/relevance scores decreased, while retrieval, citation validity, and faithfulness remained unchanged. Human review required.
- No case-level fail-to-pass improvements detected.

### Citation regressions

- No new citation regressions detected.

### New hallucinations

- No new hallucinations detected by the stored evaluator.

### Retrieval hit regressions

- No retrieval hit regressions detected.

## Infrastructure and execution checks

- Infrastructure failures: 0 → 0
- Generation failures: 0 → 0
- Evaluation failures: 0 → 0

## Configuration consistency

- embedding_model: `sentence-transformers/all-MiniLM-L6-v2` → `sentence-transformers/all-MiniLM-L6-v2` (unchanged)
- llm_model: `gemini-3.5-flash-lite` → `gemini-3.5-flash-lite` (unchanged)
- top_k: `8` → `8` (unchanged)
- similarity_threshold: `0.4` → `0.4` (unchanged)
- search_limit: `113` → `113` (unchanged)
- allowed_document_ids: `[10, 11, 12, 13, 14]` → `[10, 11, 12, 13, 14]` (unchanged)
- dataset_version: `1.0` → `1.0` (unchanged)

## Overall assessment

**Regression detected:** review the affected case IDs before accepting the latest run.

## Limitations

- This report compares the stored evaluator outputs; it does not independently verify the judge's decisions.
- A zero measured hallucination rate does not prove that the system cannot hallucinate.
- Changes in generated wording are recorded but are not automatically classified as regressions.
- Human review is still required for important company decisions.
