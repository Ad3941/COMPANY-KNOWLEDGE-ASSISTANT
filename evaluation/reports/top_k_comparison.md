# Top-K Retrieval Comparison

## Evaluation configuration

- Golden dataset: rag_golden_dataset_v1
- Answerable cases evaluated: 32
- Retrieval evaluator: evaluation/evaluators/retrieval_evaluator.py
- Configurations: K=3, K=5, K=8

## Results

| Metric | K=3 | K=5 | K=8 |
|---|---:|---:|---:|
| Hit Rate@K | 0.7500 | 0.8438 | 0.8438 |
| Precision@K | 0.3750 | 0.2625 | 0.1719 |
| Evidence Recall@K | 0.7031 | 0.7812 | 0.7812 |
| MRR@K | 0.6354 | 0.6557 | 0.6557 |

## Analysis

K=3 provides the highest precision but lower retrieval coverage.

K=5 improves hit rate and evidence recall over K=3. K=8 produces no measurable improvement over K=5 in hit rate, evidence recall, or MRR, while precision decreases.

K=5 is therefore the provisional balanced configuration based on retrieval quality.

## Retrieval latency comparison

### Configuration

- Dataset: 40 golden-dataset questions
- Top-K values: 3, 5, 8
- Similarity threshold: 0.40
- Warm-up queries: 3 per configuration
- Measured repetitions: 5 per question
- Measurement: embedding generation + FAISS search + SQLite lookups
- Answer generation: excluded
- Model startup: excluded
- Execution: local CPU environment

### Results

| Latency metric | K=3 | K=5 | K=8 |
|---|---:|---:|---:|
| Mean latency | 33.330 ms | 34.038 ms | 34.800 ms |
| Median latency | 33.151 ms | 33.990 ms | 34.755 ms |

### Analysis

K=3 recorded the lowest retrieval latency. K=5 increased mean latency by approximately 0.71 ms compared with K=3. K=8 increased it by approximately 1.47 ms.

The latency difference is relatively small in this benchmark. K=5 remains a provisional balanced configuration because it improves retrieval coverage over K=3 without the additional retrieval candidates of K=8.

These measurements represent this local test environment and should not be treated as production latency guarantees.

Raw measurements:
- `evaluation/results/retrieval_latency_results.json`
- `evaluation/results/retrieval_latency_results.csv`

