

# Company Knowledge Chatbot
## Complete Project Documentation

**Project:** Company Knowledge Chatbot  
**Framework:** Retrieval-Augmented Generation (RAG)  
**Backend:** FastAPI  
**Frontend:** Next.js / React  
**Vector Database:** FAISS  
**Metadata Database:** SQLite  
**Embedding Model:** sentence-transformers/all-MiniLM-L6-v2  
**LLM Providers:** Groq / Gemini  
**Evaluation Dataset:** Company Knowledge Assistant RAG Golden Dataset  
**Dataset Version:** 1.0  
**Dataset Size:** 40 test cases

---

# 1. Project Overview

The Company Knowledge Chatbot is an AI-powered knowledge assistant that allows users to ask questions about company documents and receive answers grounded in uploaded information.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from company documents before generating an answer through a Large Language Model (LLM).

The project also includes an automated RAG evaluation framework that measures retrieval quality, answer quality, citation correctness, hallucinations, abstention behavior, and regression.

## 1.1 Main Objectives

- Allow users to upload company knowledge documents.
- Extract and process document content.
- Store document metadata and chunks in SQLite.
- Generate vector embeddings.
- Retrieve relevant information using FAISS.
- Generate evidence-grounded answers.
- Provide source references.
- Abstain when sufficient evidence is unavailable.
- Evaluate the RAG system using a manually verified golden dataset.
- Compare baseline and experimental results.
- Detect performance regressions.

# 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React |
| Backend | Python, FastAPI |
| Database | SQLite |
| Vector Search | FAISS |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| LLM Services | Groq, Gemini |
| Evaluation | Python evaluation framework |
| Testing | Pytest |
| Version Control | Git |

# 3. System Architecture

The application has three major workflows:

1. Document ingestion.
2. RAG question answering.
3. Automated RAG evaluation.

## 3.1 Document Ingestion

The ingestion pipeline processes uploaded documents and prepares them for retrieval.

**Workflow:**

1. User uploads a document.
2. FastAPI receives the upload request.
3. File validation checks the uploaded document.
4. Text extraction reads document content.
5. Text preprocessing prepares the content.
6. Chunking divides content into smaller sections.
7. The embedding model converts chunks into vectors.
8. SQLite stores document and chunk information.
9. FAISS stores searchable vector representations.

## 3.2 RAG Question Answering

The RAG workflow follows three central stages.

### Stage A — Retrieval

1. User submits a question.
2. The system generates a query embedding.
3. FAISS performs similarity search.
4. The retriever selects relevant chunks.
5. Similarity threshold filtering removes insufficient matches.
6. The system uses document metadata and chunk information from SQLite.

### Stage B — Augmentation

The system prepares the LLM prompt using:

- User question.
- Retrieved document context.
- Instructions for evidence-grounded responses.
- Relevant source information.

### Stage C — Generation

1. The prepared prompt is sent to the LLM service.
2. The LLM generates an answer using the supplied context.
3. Source references are handled.
4. The system abstains when retrieval provides insufficient evidence.
5. The frontend displays the response.

**Core RAG architecture:**

Retrieval → Augmentation → Generation

# 4. Database and Vector Storage

## 4.1 SQLite

SQLite stores structured application information, including:

- Documents.
- Document chunks.
- Metadata.
- Conversations.

Database location:

`backend/company_knowledge.db`

## 4.2 FAISS

FAISS provides similarity search over document embeddings.

Current configuration:

- Embedding dimension: 384.
- Index type: IndexFlatIP.
- Index wrapper: IndexIDMap2.
- Similarity search: Inner product over normalized embeddings.

Vector index location:

`storage/vector_index/company_knowledge.faiss`

## 4.3 Embedding Model

The project uses:

`sentence-transformers/all-MiniLM-L6-v2`

The model converts documents and questions into 384-dimensional embeddings.

# 5. RAG Evaluation Framework — Week 4

The evaluation framework tests the existing chatbot using a golden dataset.

It is designed to measure whether the system retrieves appropriate evidence and produces accurate, grounded answers.

## 5.1 Golden Dataset

Dataset:

`evaluation/datasets/rag_golden_dataset_v1.json`

Dataset size: 40 manually verified test cases.

Categories:

| Category | Cases |
|---|---:|
| Simple factual | 8 |
| Contextual | 6 |
| Multi-chunk | 6 |
| Multi-document | 5 |
| Numerical | 4 |
| Unanswerable | 5 |
| Ambiguous | 3 |
| Paraphrased | 3 |
| **Total** | **40** |

Expected behaviors include:

- Answer.
- Abstain.
- Clarify.

## 5.2 Dataset Validation

The validation process checks dataset structure and required test-case information before evaluation begins.

The integrated evaluation run confirmed:

- Dataset validation passed.
- 40 test cases were loaded.

## 5.3 Retrieval Evaluation

The framework measures:

**Hit Rate@K:** Whether at least one relevant result appears in the top K retrieved chunks.

**Precision@K:** The proportion of retrieved chunks that are relevant.

**Evidence Recall@K:** The proportion of expected evidence retrieved within the top K results.

**Mean Reciprocal Rank (MRR):** Measures how highly the first relevant result is ranked.

## 5.4 Answer Evaluation

Generated answers are evaluated using an LLM-as-a-Judge approach.

The judge evaluates:

- Correctness.
- Relevance.
- Faithfulness.
- Hallucination.

Structured evaluation results include scores, pass/fail status, explanations, and unsupported claims.

## 5.5 Citation Evaluation

Citation evaluation checks whether answer references correspond to available retrieved sources and whether source metadata is valid.

## 5.6 Hallucination Evaluation

The evaluation framework checks whether generated answers contain claims unsupported by expected evidence.

## 5.7 Abstention Evaluation

The system is evaluated on whether it abstains when an answer cannot be supported by available information.

## 5.8 Clarification Evaluation

Ambiguous questions are evaluated to determine whether the system requests clarification instead of making unsupported assumptions.

# 6. Automated Evaluation Runner

Main runner:

`evaluation/runner/run_evaluation.py`

Execution command:

`python -m evaluation.runner.run_evaluation`

The runner performs:

1. Golden dataset loading.
2. Dataset validation.
3. Retrieval evaluation.
4. Answer generation.
5. LLM-as-a-Judge evaluation.
6. Citation evaluation.
7. Hallucination evaluation.
8. Abstention evaluation.
9. Metric calculation.
10. JSON and CSV result generation.
11. Markdown report generation.

The runner also records execution latency.

# 7. Evaluation Latency Monitoring

The integrated runner measures:

- Total execution time.
- Average time per test case.
- Retrieval time.
- Generation time.
- Answer evaluation time.
- Other overhead.

Latency is saved in:

- `evaluation_latency.json`
- `answer_evaluation_metrics.json`
- `evaluation_run_report.md`

Timing scope includes dataset validation, case processing, and metric calculation, but excludes result-file saving.

# 8. Controlled Experiments

Two controlled experiments have been implemented.

## Experiment 1 — Similarity Threshold Comparison

Report:

`evaluation/reports/experiment_1_threshold_comparison.md`

Threshold values tested:

- 0.35
- 0.40
- 0.45

The experiment compares retrieval performance and answerable-case coverage.

Key observation:

Threshold 0.35 produced the strongest gated retrieval results among the tested thresholds.

It remains an experimental candidate, not a confirmed production configuration.

## Experiment 2 — Top-K Comparison

Report:

`evaluation/reports/top_k_comparison.md`

Values tested:

- K = 3
- K = 5
- K = 8

| Metric | K=3 | K=5 | K=8 |
|---|---:|---:|---:|
| Hit Rate | 75.00% | 84.38% | 84.38% |
| Precision@K | 37.50% | 26.25% | 17.19% |
| Evidence Recall@K | 70.31% | 78.12% | 78.12% |
| MRR@K | 63.54% | 65.57% | 65.57% |

Key observation:

K=5 provides a useful balance between retrieval coverage and precision in these experiments.

This is an experimental observation, not a production configuration change.

# 9. Baseline and Integrated Evaluation Results

The latest verified integrated run:

**Run ID:** `a21c966d-e032-4a6b-9a0c-b7089479ddce`

**Execution date:** 23 December 2026

**Dataset size:** 40 cases.

## 9.1 Retrieval Results

| Metric | Result |
|---|---:|
| Hit Rate@8 | 84.38% |
| Precision@8 | 17.19% |
| Evidence Recall@8 | 78.12% |
| MRR@8 | 65.57% |

## 9.2 Answer Evaluation Results

| Metric | Result |
|---|---:|
| Overall pass rate | 72.50% |
| Evaluation coverage | 100% |
| Abstention accuracy | 100% |
| Clarification accuracy | 33.33% |
| Citation pass rate | 97.50% |
| Hallucination rate | 0% |
| Judge errors | 0 |
| Generation failures | 0 |
| Evaluation failures | 0 |

29 of 40 cases passed overall answer evaluation.

These results describe this specific run and dataset. They do not establish universal chatbot accuracy or guarantee zero hallucinations in production.

# 10. Regression Testing

Regression comparison checks changes between a baseline run and a newer run.

It identifies:

- Overall evaluation regressions.
- Previously passing cases that fail.
- Citation regressions.
- New hallucinations.
- Retrieval hit regressions.
- Improvements.

Main implementation:

`evaluation/experiments/regression_comparison.py`

Generated reports:

- `evaluation/results/regression_comparison.json`
- `evaluation/results/regression_comparison.csv`
- `evaluation/reports/regression_comparison.md`

Latest verified comparison:

- Cases compared: 40.
- Regressions: 1.
- Improvements: 0.
- Citation regressions: 0.
- New hallucinations: 0.
- Retrieval hit regressions: 0.

GOLD-024 was classified as `JUDGE_SCORE_ONLY_REVIEW`. It requires human review because answer judge scores decreased while retrieval and citation checks remained unchanged.

# 11. Testing

The project evaluation tests were previously verified:

**34 tests passed.**

Coverage includes:

- Dataset validation.
- Retrieval metrics.
- Answer evaluation.
- Citation evaluation.
- Hallucination evaluation.
- Abstention evaluation.
- Runner behavior.
- Retry and quota handling.
- Result persistence.

The latest integrated runner was also executed successfully across all 40 cases, and its latency output was verified in both JSON and Markdown.

A fresh full test-suite execution after the latest latency change remains to be confirmed.

# 12. Project Directory Structure

Important project locations:

```text
company_knowledge_chatbot/
│
├── backend/
│   ├── app/
│   ├── company_knowledge.db
│   └── requirements.txt
│
├── frontend/
│
├── storage/
│   └── vector_index/
│
├── evaluation/
│   ├── datasets/
│   │   └── rag_golden_dataset_v1.json
│   │
│   ├── evaluators/
│   ├── experiments/
│   ├── runner/
│   │   └── run_evaluation.py
│   │
│   ├── reports/
│   ├── results/
│   └── tests/
│
├── docs/
│   ├── architecture.md
│   └── rag-testing-report.md
│
└── README.md
```

This is a high-level directory overview; individual files may differ as the project evolves.

# 13. Running the Evaluation

Activate the project environment and navigate to the project root.

PowerShell:

```powershell
.\backend\venv\Scripts\Activate.ps1
```

For offline model loading when the required model is already cached:

```powershell
$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
```

Run the evaluation:

```powershell
python -m evaluation.runner.run_evaluation
```

Run the evaluation tests:

```powershell
python -m pytest evaluation/tests -v
```

Run regression comparison:

```powershell
python -m evaluation.experiments.regression_comparison
```

# 14. Limitations and Future Improvements

Known areas requiring further attention:

1. Improve retrieval for weak-evidence questions.
2. Improve clarification behavior for ambiguous questions.
3. Investigate answer-quality failures in the golden dataset.
4. Improve the consistency of citation and evidence utilization.
5. Review LLM service availability and retry behavior.
6. Perform human review of regression flags.
7. Complete and verify the final architecture diagram.
8. Run the complete test suite after the latest code changes.

The evaluation results should be treated as measurements of the current test dataset, not as guarantees of production performance.

# 15. Final Project Status

## Verified completed

- Existing RAG application.
- Document ingestion and vector retrieval workflow.
- 40-case golden dataset.
- Dataset validation.
- Retrieval evaluation.
- Answer evaluation.
- LLM-as-a-Judge scoring.
- Citation and hallucination evaluation.
- Abstention and clarification evaluation.
- Automated evaluation runner.
- Baseline evaluation artifacts.
- Two controlled experiments.
- Regression comparison.
- JSON and CSV evaluation outputs.
- Latency measurements.
- Markdown evaluation run report.


# Conclusion

The Company Knowledge Chatbot combines document-based Retrieval-Augmented Generation with an automated evaluation framework.

Its architecture separates document ingestion, retrieval, prompt augmentation, answer generation, and evaluation.

The Week 4 evaluation framework provides measurable evidence of retrieval quality, answer quality, citation correctness, abstention behavior, latency, and regression.

The project is designed to support continuous improvement while keeping important decisions and sensitive company information subject to appropriate human review.

