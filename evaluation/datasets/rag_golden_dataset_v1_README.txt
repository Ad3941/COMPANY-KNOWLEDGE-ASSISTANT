RAG GOLDEN DATASET v1.0
Created: 2026-12-17
Total test cases: 40

Category distribution:
- simple_factual: 8
- contextual: 6
- multi_chunk: 6
- multi_document: 5
- numerical: 4
- unanswerable: 5
- ambiguous: 3
- paraphrased: 3

Files:
- rag_golden_dataset_v1.json: canonical structured dataset.
- rag_golden_dataset_v1.csv: spreadsheet-friendly review copy.

Each case includes:
- unique ID
- category
- question
- expected behavior (answer / abstain / clarify)
- reference answer
- evidence source, page/section, and supporting excerpt
- notes where calculation, source separation, or expected behavior needs care

Important validation notes:
1. The five source documents are the only evidence scope for this dataset.
2. The frontend test report mentions other PDFs, but those are not treated as available source documents unless separately confirmed in the current RAG database.
3. The report's 106 SQLite chunks / 106 FAISS vectors are historical test-report facts, not a claim about the current database state.
4. Multi-document cases intentionally request independent facts from more than one file. The answer must keep facts attributed to their own sources and must not imply an unsupported relationship.
5. Unanswerable cases are limited to details explicitly absent or stated as unspecified in the source scope.
6. Ambiguous cases require clarification; they are not unanswerable.
7. Database document IDs reflect the user's current GET /api/documents output and should be revalidated if the database changes.
8. This is a manually authored reference dataset based on the uploaded source content. Before formal evaluation, validate each reference against the exact chunks actually indexed in the running RAG system.
