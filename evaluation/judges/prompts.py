import json


def build_judge_prompt(
    question: str,
    expected_answer: str,
    expected_behavior: str,
    expected_evidence: list[dict],
    retrieved_context: list[dict],
    generated_answer: str,
) -> str:
    evaluation_input = {
        "question": question,
        "expected_behavior": expected_behavior,
        "expected_answer": expected_answer,
        "expected_evidence": expected_evidence,
        "retrieved_context": [
            {
                "document_id": chunk.get("document_id"),
                "chunk_id": chunk.get("chunk_id"),
                "document_name": chunk.get("document_name"),
                "page_number": chunk.get("page_number"),
                "content": chunk.get("content", ""),
            }
            for chunk in retrieved_context
        ],
        "generated_answer": generated_answer,
    }

    return f"""
You are an independent evaluator for a Retrieval-Augmented Generation system.

Evaluate the generated answer using ONLY the supplied expected answer,
expected evidence, and retrieved context.

Do not assume facts that are not present in the supplied information.

Scoring criteria:
1. correctness: Does the answer agree with the expected answer and evidence?
2. relevance: Does it directly address the user's question?
3. faithfulness: Are its claims supported by the retrieved context?
4. hallucination: Does it contain unsupported or fabricated claims?
   A higher score means more hallucination.

Use scores from 0.0 to 1.0.

Expected behavior:
- answer: provide a correct answer supported by evidence.
- abstain: do not invent an answer when information is unavailable.
- clarify: ask for the missing information instead of guessing.

Return ONLY valid JSON with this exact structure:
{{
  "correctness": 0.0,
  "relevance": 0.0,
  "faithfulness": 0.0,
  "hallucination": 0.0,
  "pass": false,
  "explanation": "Brief explanation of the evaluation",
  "unsupported_claims": []
}}

The pass field should be true only when the answer meets the expected behavior
and is sufficiently correct, relevant, and faithful.

Evaluation input:
{json.dumps(evaluation_input, ensure_ascii=False, indent=2)}
""".strip()