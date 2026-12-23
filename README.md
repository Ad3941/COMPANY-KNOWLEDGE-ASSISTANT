# Company Knowledge Assistant

A full-stack Retrieval-Augmented Generation (RAG) application that answers questions using uploaded company documents.

## Existing Application
- FastAPI backend and Next.js frontend.
- PDF, DOCX and TXT document ingestion.
- SHA-256 duplicate-file detection.
- Text chunking and 384-dimensional embeddings using sentence-transformers/all-MiniLM-L6-v2.
- FAISS vector retrieval and SQLite metadata storage.
- Configured LLM provider and model for answer generation.
- Document-based answers with source references.

## Week 4: RAG Evaluation

The evaluation framework uses a manually verified golden dataset of 40 test cases.

It evaluates:
- Dataset schema and validation.
- Precision@K, Evidence Recall@K, Hit Rate@K and MRR.
- Answer correctness, relevance and faithfulness using an LLM judge.
- Citation validity and hallucination indicators.
- Abstention and clarification behavior.
- Regression comparisons between evaluation runs.

## Environment Setup

Run commands from the project root.

Activate the existing environment:

    .\backend\venv\Scripts\Activate.ps1

For offline Hugging Face model loading, when the model is cached:

    $env:HF_HUB_OFFLINE = "1"
    $env:TRANSFORMERS_OFFLINE = "1"

## Run Tests

    python -m pytest evaluation/tests -v

## Run Integrated Evaluation

    python -m evaluation.runner.run_evaluation

Each evaluation run is saved separately to preserve previous results.

## Run Regression Comparison

    python -m evaluation.experiments.regression_comparison

The comparison generates JSON, CSV and Markdown reports.

## Controlled Experiments

The project includes:
- Similarity threshold comparison.
- Top-K retrieval comparison.
- Retrieval latency benchmark.

Experiments do not change production RAG settings.

## Limitations

- Results represent the tested dataset and configuration, not universal accuracy.
- LLM-as-a-Judge scores can vary and require human review.
- Retrieval metrics measure evidence discovery, not complete answer correctness.
- Regression classifications are investigation signals, not proof of a system defect.
- Consequential company decisions require human review.
- Evaluation requires configured model credentials and access unless components are mocked.

## Evaluation Artifacts

See evaluation/datasets, evaluation/results, evaluation/reports, evaluation/experiments and evaluation/tests.
