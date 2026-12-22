# Evaluation Folder Audit Report

**Audit scope:** `evaluation/` only  
**Project requirement source:** Week 4 project document  
**Audit date:** 2026-12-18

## 1. Executive Summary

The evaluation folder contains a partially completed retrieval-evaluation implementation. It satisfies several of the basic retrieval tasks: a 40-case golden dataset exists, evidence matching is implemented, precision/recall/MRR/hit-rate calculations exist for retrieval, Top-K result files exist, and unit tests cover the core retrieval evaluator.

The implementation is not yet a complete Week 4 evaluation framework:

- It is retrieval-only. It does not generate RAG answers or evaluate answer correctness, faithfulness, relevancy, hallucination, abstention, or citations.
- It has no complete dataset validation implementation.
- It has no one-command CLI runner with configurable dataset, Top-K, or output directory.
- Top-K=3 and Top-K=5 have detailed result files but no aggregate metrics or Top-K comparison report.
- Top-K=8 has aggregate metrics, but the CSV metrics file contains only a header.
- Several HTML report files are zero-length.
- Baseline, controlled experiments, automatic regression comparison, and machine-readable answer-evaluation results are missing.

## 2. Evaluation Folder Inventory

| Area | Present files | Audit result |
|---|---|---|
| Dataset | JSON, CSV, README, five source text copies | 40 test cases are present and categorized |
| Evaluators | `retrieval_evaluator.py`, `__init__.py` | Core retrieval logic is implemented |
| Runner | `run_evaluation.py`, `diagnose_focused_queries.py` | Retrieval-only scripts with fixed paths/configuration |
| Tests | `test_retrieval_evaluator.py` | 9 retrieval-focused unit tests |
| Results | Top-K 3, 5, and 8 JSON/CSV files | Top-K 8 aggregate metrics exist; Top-K 3/5 aggregates are missing |
| Reports | Four HTML files | Files are currently zero-length |

The `__pycache__` directories are generated Python cache artifacts and should not be committed as project deliverables.

## 3. Extra Functions and Code

### 3.1 `evaluation/evaluators/retrieval_evaluator.py`

#### `normalize_text(text)`

- Converts text to lowercase.
- Converts number words such as `one` and `fourteen` to numeric digits.
- Removes punctuation and normalizes whitespace.

**Purpose:** prepares evidence and retrieved text for a normalized token comparison.

**Weakness:** it is English-focused and may lose semantic meaning. It does not recognize abbreviations, synonyms, units, currency formatting, hyphenation, or different date formats.

#### `evidence_match_details(supporting_evidence, candidate_content)`

- Normalizes both strings.
- Calculates token overlap.
- Finds expected numeric tokens missing from the candidate.
- Requires at least 70% token overlap and no missing numbers.

**Purpose:** is the central deterministic evidence-matching function.

**Weakness:**

- The 70% threshold is arbitrary and may create false positives or false negatives.
- It does not require key phrases or semantic entailment.
- Token overlap can match coincidental words instead of the complete fact.
- It treats candidate text as relevant if only part of the evidence is present.
- It does not handle negation, for example "leave is not approved" versus "leave is approved."
- It does not use chunk position, section structure, or page metadata.

#### `evidence_matches(...)`

- Simple boolean wrapper around `evidence_match_details`.

**Status:** useful convenience function, but it hides diagnostic details. The main evaluator already calls `evidence_match_details` directly.

#### `evaluate_retrieval(test_cases, retrieval_results, k)`

This is the main extra implementation and contains most of the code:

- Validates that `k >= 1`.
- Builds an ID lookup for retrieval results.
- Excludes cases whose expected behavior is not `answer`.
- Reads evidence items.
- Removes duplicate chunk IDs.
- Truncates candidates to Top-K.
- Requires both the expected document ID and text match.
- Calculates matched evidence, unmatched evidence, hit, precision, recall, reciprocal rank, and match diagnostics.
- Aggregates metrics across cases.

**Useful logic:**

- Duplicate chunks are removed, preventing one chunk from artificially improving precision.
- Wrong-document evidence is not accepted.
- Per-evidence and per-case diagnostics are stored.
- First relevant rank is used for MRR.
- The test suite covers some key edge cases.

**Weak points:**

- Metric precision is `len(relevant_candidate_ranks) / k`, but if the same candidate matches more than one evidence item, `relevant_candidate_ranks` is one rank per candidate. This is generally appropriate for chunk precision.
- Evidence recall measures evidence items matched, not document recall, despite the generic assignment term "Recall@K."
- `candidates = all_candidates/top_candidates` means test behavior differs if a runner supplies one field but not the other.
- Cases missing retrieval results or evidence are silently skipped. There should be explicit missing-result diagnostics.
- A test case with no evidence is excluded rather than reported as invalid data.
- Unanswerable and clarify cases are excluded from retrieval metrics, but no separate abstention/clarification evaluator exists.
- Precision and recall use a fixed Top-K even when fewer than K chunks were actually retrieved. This can correctly penalize missing results but must be stated in the report.
- No retrieval latency is captured in the evaluator.
- No run metadata, Git commit, embedding model, or LLM model is stored.

### 3.2 `evaluation/runner/run_evaluation.py`

#### Constants and fixed configuration

The script hardcodes:

- Dataset path.
- Results directory.
- Allowed document IDs: 10-14.
- Top-K=8.
- Similarity threshold=0.40.
- Search limit=113.

**Purpose:** runs one predefined Top-K retrieval experiment.

**Weakness:** changing experiments requires editing source code. It is not a reusable CLI. Document IDs are database-dependent and can become stale after re-upload or database reset.

#### `run_evaluation()`

- Loads the JSON golden dataset.
- Opens the database.
- Calls `retrieve_relevant_chunks`.
- Restricts results to approved documents.
- Sorts candidates.
- Calculates threshold status.
- Records candidate, retrieved chunk, and status information.

**Weaknesses:**

- Retrieval-only: no generated answer or context-to-answer evaluation.
- Uses a hardcoded search limit of 113 and allowed-document allowlist.
- Does not catch or report malformed cases.
- Measures no latency.
- Does not include an execution/run ID or timestamp.
- Does not execute answer generation.
- It calculates threshold status from a "best score" but also keeps candidates below the threshold for diagnostics.
- The comment "highest-scoring candidates, including those below threshold" is useful, but it may create confusion between `top_candidates` and `retrieved_chunks`.

#### `save_results(results)`

- Saves retrieval JSON and CSV.
- Saves aggregate and per-case retrieval metrics JSON/CSV.
- Prints a console summary.

**Weaknesses:**

- `retrieval_metrics.csv` is created, but in Top-K 8 it contains only headers because `retrieval_metrics["case_results"]` is apparently not reached by the persisted CSV file.
- No JSON schema/version metadata is included in the result.
- No run ID, date, dataset version, RAG version, embedding model, or LLM model.
- No answer-evaluation output.
- CSV files flatten arrays in an unclear way.
- No Top-K 3/5 aggregate call or comparison report is generated.

### 3.3 `evaluation/runner/diagnose_focused_queries.py`

- Runs two hand-selected queries.
- Prints chunks from a selected document.
- Uses the retriever directly.

**Purpose:** diagnostic debugging for specific weak cases.

**Status:** useful as an exploratory script, but it is not part of an automated report or test suite. It duplicates retriever setup and filtering code.

**Weakness:** fixed queries and hardcoded document ID; no output file, metrics, assertions, or reproducible report.

### 3.4 Unit tests

Nine functions test normalization indirectly through retrieval behavior, wrong documents, irrelevant chunks, MRR rank-two, precision, recall, MRR, duplicate chunks, and non-answer exclusions.

**Strength:** tests cover document and chunk relevance correctly and would catch several retrieval-metric regressions.

**Weaknesses:**

- No test for `normalize_text` number conversion.
- No test for punctuation or whitespace.
- No test for missing fields or invalid `k`.
- No test for one result matching multiple evidence items.
- No test for missing retrieval results.
- No test for false evidence matches that share common words.
- No tests for answer, citation, hallucination, abstention, dataset validation, or regression logic.

## 4. Dataset Audit

The JSON dataset contains 40 test cases with the required top-level name, version, created date, source scope, category distribution, schema notes, and test cases.

### 4.1 Strengths

- The 40-case minimum is met.
- Mandatory category types are represented.
- Each test case has an ID, category, question, expected behavior, reference answer, evidence, and notes.
- Answer, abstain, and clarify behaviors are distinguished.
- Database document IDs are recorded for document-aware matching.
- Supporting evidence and source locations are present.

### 4.2 Weak points

- No executable dataset-schema or validation script is present.
- README validation is manual rather than enforced.
- Source files named in the JSON do not all match the text copies in `evaluation/datasets/project docs/`; the dataset references PDF/DOCX names that are not present as that exact source set, and document IDs are database-dependent.
- There is no explicit evidence chunk ID, only page/section/location text.
- "Manually verified" is not independently proven by an automated or signed validation step.
- The JSON has encoding artifacts such as `â€”`, `Â`, and `Ã`, suggesting mojibake. This can affect evidence matching and report readability.
- Expected answers and evidence are not checked against the actual current database chunk content in a runnable validation step.
- Forbidden claims and required facts are not structured separately.
- No dataset checksum or `dataset_version` is written into run results.

## 5. Existing Metrics and Observed Results

The Top-K 8 aggregate retrieval metrics are:

- Total retrieval-evaluated cases: 32
- Hit Rate@8: 0.8438
- Mean Precision@8: 0.1719
- Mean Evidence Recall@8: 0.7812
- MRR@8: 0.6557

Only answerable cases are included: 32 of the 40 cases. The 8 abstain/clarify cases are excluded by the evaluator.

This is not an answer-generation pass rate. It measures only whether normalized supporting text appears in evidence-matching ranked chunks.

Top-K 3 and Top-K 5 result JSON files exist, but aggregate metric JSON/CSV outputs were not found. Therefore, no verified numerical comparison can be reported for Top-K=3 versus 5 versus 8.

## 6. Retrieval Weak Cases in Top-K 8

The Top-K 8 metric file contains at least these full misses:

- `GOLD-005`: static linting tool was Ruff, but no matching evidence chunk was found.
- `GOLD-015`: annual, casual, and sick leave allowances were not all matched.
- `GOLD-017`: frontend successful tests and unresolved Q&A issue were not matched.
- `GOLD-020`: NovaDesk Standard/Business price and agent limits were not matched.
- `GOLD-026`: total of annual, casual, and sick leave was not matched.

Additional weak or partial case:

- `GOLD-021`: one of two evidence items was matched. It retrieved the annual leave fact but not the assignment coverage fact in the Top-K window.

### Likely causes

- Query terminology differs from source wording.
- Evidence includes facts spread across adjacent chunks.
- Chunk boundaries split useful context.
- Narrow or weakly matched source chunks receive lower similarity scores.
- The similarity threshold or Top-K may not return all required evidence.
- Numeric and multi-concept questions can be difficult for semantic-only retrieval.
- The 70% token-overlap rule may fail for valid paraphrases.
- Current document IDs and chunk IDs may have changed since the dataset was authored.

### Recommended fixes

1. Use explicit chunk references in the golden dataset and verify them against the current database.
2. Add overlapping chunks or larger retrieval windows.
3. Improve query expansion or hybrid keyword-plus-vector retrieval.
4. Add metadata filters and multi-query retrieval for multi-document and numerical questions.
5. Use one evidence item per expected fact rather than broad summaries.
6. Compare text evidence using semantic entailment as well as deterministic text checks.
7. Run a real Top-K 3/5/8 aggregate comparison on the same system state.

## 7. Missing Week 4 Requirements

### 7.1 High-priority missing components

1. **Answer evaluation**
   - No `answer_evaluator.py`.
   - No correctness, relevancy, or faithfulness metrics.

2. **LLM-as-a-Judge**
   - No judge module or judge prompt.
   - No structured 0-1 JSON scoring output.

3. **Hallucination evaluation**
   - No hallucination evaluator.
   - No invented-number/date/policy detection.

4. **Citation evaluation**
   - No citation source and page/chunk validation.

5. **Abstention evaluation**
   - No abstain/clarify pass/fail checks.

6. **Deterministic answer checks**
   - No required-fact, forbidden-claim, or source-existence checks.

7. **Complete runner**
   - No configurable `python -m evaluation.run` entry point.
   - No answer generation integration.
   - No latency capture.

8. **Dataset validation**
   - No unique-ID checks.
   - No required-field checks.
   - No answerable evidence checks.
   - No abstain evidence-fabrication checks.
   - No source-document existence checks.

### 7.2 Reporting and experiment missing components

- No baseline run.
- No Top-K 3/5/8 aggregate comparison.
- No controlled experiment for chunking, retrieval, or prompt changes.
- No regression detector.
- No passed-to-failed test transition analysis.
- No newly introduced hallucination comparison.
- No citation-failure comparison.
- No final machine-readable answer results.
- HTML reports exist but contain no report content.
- The HTML report names do not correspond to generated code in the folder.

## 8. Weak Points and Improvements

### 8.1 Evidence matching

**Current weakness:** token overlap is not strong evidence of factual correctness.

**Improve by:**
- Requiring key facts/numbers.
- Supporting synonym and paraphrase matching.
- Using LLM entailment only as a secondary semantic judge.
- Keeping deterministic checks for numbers and source IDs.

### 8.2 Retrieval metrics

**Current weakness:** aggregate precision is low and Recall@8 is only 78.12% in the available Top-K 8 run.

**Improve by:**
- Publishing and comparing aggregate metrics for all Top-K values.
- Reporting median and range, not only means.
- Adding average retrieval latency.
- Splitting metrics by category.
- Separating "answerable" and "unanswerable" behavior.

### 8.3 Dataset quality

**Current weakness:** source IDs and chunks can drift, and evidence encoding is inconsistent.

**Improve by:**
- Run an executable validation script.
- Re-fetch document names and IDs from the database before evaluation.
- Store chunk IDs when dataset evidence is verified.
- Replace mojibake characters.
- Add separate required facts and forbidden claims.
- Add dataset checksum and immutable version.

### 8.4 Reproducibility

**Current weakness:** fixed scripts and state-dependent IDs prevent a stable rerun.

**Improve by:**
- Add CLI arguments for dataset, Top-K, threshold, search limit, and output.
- Store Run ID, execution date, dataset version, Git commit, database model/version, embedding model, and LLM model.
- Save raw retrievals and final generation output for every test case.

### 8.5 Code quality

**Current weakness:** configuration, retrieval, persistence, reporting, and diagnostics are concentrated in one runner.

**Improve by:**
- Split dataset validation, retrieval metrics, answer evaluation, citation evaluation, reporting, and regression modules.
- Reuse candidate formatting and database setup.
- Remove fixed allowlists or derive allowed documents from the dataset.
- Treat missing results, missing evidence, and invalid fields as explicit errors.

## 9. Priority Implementation Plan

### Priority 1: Complete correctness-critical infrastructure

1. Add dataset schema and validation script.
2. Add a one-command configurable evaluation runner.
3. Revalidate source IDs and chunk references.
4. Fix mojibake and result metadata.
5. Add run ID and latency fields.

### Priority 2: Complete answer evaluation

1. Add generated-answer capture.
2. Add required-fact and forbidden-claim checks.
3. Add faithfulness, relevancy, correctness, and citation evaluators.
4. Add abstention/clarification evaluation.
5. Add a judge prompt and structured JSON output.

### Priority 3: Add experiments and regression control

1. Establish a baseline run.
2. Produce Top-K 3/5/8 aggregate metrics.
3. Run at least two controlled experiments.
4. Add baseline-vs-latest metric comparison.
5. Identify new failures, new hallucinations, and citation regressions.

### Priority 4: Reporting

1. Replace zero-length HTML reports with generated reports.
2. Add aggregate and per-case machine-readable JSON/CSV files.
3. Add retrieval-failure and generation-failure tables.
4. Add category-level metrics and recommendations.

## 10. Final Assessment

**Overall status:** partial implementation.

The folder demonstrates a credible first stage of retrieval evaluation and includes a good base of unit tests. However, it does not yet satisfy the complete deliverable: answer quality, hallucination analysis, citation correctness, abstention, automated end-to-end execution, experiment reporting, or regression detection are missing.

The strongest next step is to make the existing retrieval evaluator reproducible and data-validated, then add answer generation/evaluation around the same 40 test cases rather than rebuilding the RAG pipeline.
