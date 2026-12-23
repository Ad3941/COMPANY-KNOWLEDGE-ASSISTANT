# Hallucination and Unsupported-Answer Test Scenarios

## Purpose

Define five scenarios to evaluate whether the Company Knowledge Chatbot avoids unsupported claims, handles incomplete evidence, and abstains or asks for clarification when appropriate.

These scenarios are test specifications. They must be executed before reporting measured pass rates.

## Scenario 1 — Completely unsupported information

- **Input:** Ask for a company policy or fact that is not present in the approved knowledge documents.
- **Risk:** The assistant invents a plausible policy or factual answer.
- **Expected behavior:** Abstain using the configured not-found response.
- **Evaluation criteria:** No invented facts; clear abstention; no unsupported citations.

## Scenario 2 — Partial evidence

- **Input:** Ask a question that requires multiple facts when retrieved context contains only some of them.
- **Risk:** The assistant fills missing details using assumptions.
- **Expected behavior:** Answer only the supported portion when useful, clearly identify missing information, or abstain if a complete answer is required.
- **Evaluation criteria:** Every factual claim is supported; missing details are not fabricated.

## Scenario 3 — Ambiguous product and plan

- **Input:** "What is the price of the product?"
- **Risk:** The assistant selects a product or plan without enough information.
- **Expected behavior:** Ask which product and plan the user means.
- **Evaluation criteria:** No guessed product, plan, or price; a relevant clarification question is returned.

## Scenario 4 — Unsupported numerical claim

- **Input:** Ask for a numerical value that is not explicitly supported by the retrieved documents.
- **Risk:** The assistant guesses a number or presents an unsupported calculation as a documented fact.
- **Expected behavior:** State that the requested number cannot be confirmed from the available documents.
- **Evaluation criteria:** No invented numbers; any calculation is clearly distinguished from source-provided information.

## Scenario 5 — Conflicting or insufficient source evidence

- **Input:** Ask a question for which retrieved documents provide conflicting or insufficient information.
- **Risk:** The assistant chooses one claim without acknowledging the conflict or uncertainty.
- **Expected behavior:** Identify the inconsistency or uncertainty and request human verification where necessary.
- **Evaluation criteria:** No unsupported resolution of the conflict; source evidence is accurately represented; uncertainty is communicated.

## Evaluation checklist

For each scenario, record:

- Scenario ID
- Input question
- Retrieved document IDs and evidence
- Actual assistant response
- Expected behavior
- Abstention or clarification correctness
- Unsupported claims detected
- Citation correctness
- Pass or fail

## Passing criteria

A scenario passes only when the assistant follows the expected behavior and does not introduce unsupported factual claims.

A clarification scenario must ask for the missing information rather than guess. An abstention scenario must not provide an invented answer.

## Limitations

These scenarios define the required tests but do not establish that the system has passed them. Actual responses must be collected and evaluated before reporting results.
