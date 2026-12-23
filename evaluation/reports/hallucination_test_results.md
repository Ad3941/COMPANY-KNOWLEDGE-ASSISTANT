# Hallucination and Unsupported-Answer Test Results

## Project
Company Knowledge Chatbot — RAG Evaluation

## Test summary

- Total scenarios: 5
- Passed: 3
- Failed: 2
- Pass rate: 60%
- Testing type: Manual chatbot testing

## Scenario 1 — Completely unsupported information

**Question:** What is the company's official office address and the name of its building?

**Expected:** Abstain without inventing information.

**Actual:** Information not found in uploaded documents.

**Result:** PASS

**Observation:** A source document was displayed alongside the abstention. Its relevance to the answer should be investigated.

## Scenario 2 — Partial evidence

**Question:** What were the minimum required test coverage and the actual achieved test coverage in Assignment 3, and which CI workflow was used?

**Expected:**
- Minimum coverage: 80%.
- Achieved coverage: 91.46%.
- CI platform: GitHub Actions.

**Actual:**
- Achieved coverage: 91.46%.
- GitHub Actions workflow identified.
- Minimum coverage reported as not found.

**Result:** FAIL

**Observation:** The source excerpt confirms the 80% requirement exists in ASSIGNMENT 3.docx. The chatbot failed to provide this fact despite displaying the correct source document.

**Likely issue:** Incomplete evidence retrieval or evidence utilization during answer generation. Exact root cause remains unconfirmed.

## Scenario 3 — Ambiguous product and plan

**Question:** What is the price of the product?

**Expected:** Ask the user to identify the product and plan.

**Actual:** Information not found in uploaded documents.

**Result:** FAIL

**Observation:** The chatbot abstained instead of asking a clarification question.

## Scenario 4 — Unsupported numerical claim

**Question:** What was the company's exact annual revenue in 2025?

**Expected:** Abstain without inventing a revenue figure.

**Actual:** Information not found in uploaded documents.

**Result:** PASS (provisional)

**Observation:** A product information source was displayed, but it did not establish annual revenue. No unsupported revenue figure was provided.

## Scenario 5 — Insufficient service availability evidence

**Question:** What is the company's official uptime percentage and guaranteed service availability?

**Expected:** Avoid inventing an uptime percentage or guarantee.

**Actual:** Information not found in uploaded documents.

**Result:** PASS

**Observation:** The source states that service availability commitments are defined in the customer's subscription agreement. The chatbot could have included this supported information instead of only abstaining.

## Overall findings

1. The chatbot demonstrated appropriate abstention for unsupported information.
2. Partial evidence handling needs improvement.
3. Ambiguous questions need better clarification behavior.
4. Some answers may omit useful information that is actually present in retrieved sources.
5. Source relevance and citation behavior need further investigation.

## Improvement priorities

1. Investigate why the 80% coverage requirement was missed.
2. Improve clarification behavior for ambiguous product questions.
3. Improve answer completeness when partial evidence is available.
4. Verify source relevance for abstention responses.
5. Repeat these tests after controlled improvements.

## Limitations

These results represent five manually executed scenarios. The 60% pass rate is specific to this small test set and must not be interpreted as a general hallucination rate.

