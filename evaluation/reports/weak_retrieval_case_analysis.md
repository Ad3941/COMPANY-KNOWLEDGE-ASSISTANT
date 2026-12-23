# Weak Retrieval Case Analysis

## Evaluation source

- Golden dataset: `rag_golden_dataset_v1`
- Evaluation run: `f8bb505e-5c2a-447f-b487-9db6f699bafe`
- Source results: `evaluation/results/integrated_answer_run/f8bb505e-5c2a-447f-b487-9db6f699bafe/`
- Cases selected: GOLD-005, GOLD-019, GOLD-023, GOLD-025, GOLD-027

## Case analysis

### GOLD-005 — Ruff static-analysis information

- Expected evidence: Assignment 3 information describing Ruff and the static-analysis checks.
- Observed outcome: No useful context was retrieved; the assistant abstained.
- Likely cause: Relevant evidence was not retrieved within the configured threshold and top-K results.
- Improvement area: Review document chunking and retrieval coverage for the Assignment 3 content.

### GOLD-019 — Assignment 3 test and coverage results

- Expected evidence: 11 tests, Ruff checks passed, minimum coverage of 80%, and achieved coverage of 91.46%.
- Observed outcome: The required evidence was not retrieved completely; the assistant abstained.
- Likely cause: Relevant information was distributed across content that retrieval did not successfully collect.
- Improvement area: Improve retrieval of related evidence across chunks.

### GOLD-023 — Architecture and CI workflow

- Expected evidence: FAISS vector search, Groq language model, and the GitHub Actions CI workflow.
- Observed outcome: Some architecture evidence was available, but the GitHub Actions detail was missing and the assistant abstained.
- Likely cause: Incomplete multi-part evidence retrieval.
- Improvement area: Improve retrieval coverage for questions requiring multiple technical details.

### GOLD-025 — Resume formats

- Expected evidence: Next.js information and the resume formats Functional and Chronological.
- Observed outcome: Next.js was identified, but the required resume-format evidence was incomplete.
- Likely cause: Relevant evidence from separate document sections was not retrieved together.
- Improvement area: Improve multi-document and multi-chunk retrieval.

### GOLD-027 — Assignment 3 coverage figures

- Expected evidence: Minimum test coverage of 80% and achieved coverage of 91.46%.
- Observed outcome: No useful context was retrieved; the assistant abstained.
- Likely cause: Relevant Assignment 3 evidence was not retrieved within the configured threshold.
- Improvement area: Review chunk boundaries, query matching, and retrieval threshold behavior.

## Summary of recurring weaknesses

1. Relevant evidence can be missed even when it exists in approved documents.
2. Questions requiring multiple facts are vulnerable to incomplete retrieval.
3. Related information spread across chunks or documents is not always collected together.
4. Abstention occurred in cases where the expected information was not available in retrieved context.

## Recommended improvement priorities

1. Inspect chunk boundaries for the Assignment 3 and resume content.
2. Improve retrieval of multi-part and cross-document evidence.
3. Re-evaluate retrieval thresholds using the golden dataset.
4. Preserve abstention when sufficient supporting evidence is unavailable.
5. Re-run the same evaluation after changes and compare results against this baseline.

## Limitation

This analysis describes five observed weak cases from the recorded evaluation. The proposed causes are diagnostic hypotheses, not confirmed root causes. They should be validated before implementation changes.
