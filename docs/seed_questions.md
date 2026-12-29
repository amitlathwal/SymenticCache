# Seed Questions — FastAPI Knowledge Assistant

## Corpus

- FastAPI English Tutorial – User Guide
- Source: https://fastapi.tiangolo.com/tutorial/
- Markdown: https://github.com/fastapi/fastapi/tree/master/docs/en/docs/tutorial
- License: MIT (https://github.com/fastapi/fastapi/blob/master/LICENSE)
- Source revision: to be recorded at ingestion in Week 2.

The expected answers below are paraphrased from the identified tutorial sections. They are evaluation ground truth, not actual RAG outputs. Keep this file out of the ingested document set.

## Answerable questions (5)

### A01 — Optional query parameters

**Question:** How do I make a string query parameter optional in FastAPI?

**Expected answer:** Declare a default value of `None`, such as `q: str | None = None`. FastAPI will accept requests that omit the parameter.

**Evidence:** [Query Parameters](https://fastapi.tiangolo.com/tutorial/query-params/) — section “Optional parameters”; the paragraph introducing the default value and the example of the optional `q` parameter.

### A02 — Request body validation

**Question:** What does FastAPI automatically do when a path operation accepts a Pydantic request-body model?

**Expected answer:** It parses the JSON body, performs supported type conversions, validates the data and reports validation errors. It also generates a schema for OpenAPI and the interactive API documentation.

**Evidence:** [Request Body](https://fastapi.tiangolo.com/tutorial/body/) — section “Results”; the list explaining the effects of declaring a Pydantic model parameter.

### A03 — Response model filtering

**Question:** Can FastAPI exclude extra fields returned by an endpoint when I declare a response model?

**Expected answer:** Yes. Under normal model-based response serialization, FastAPI uses the declared response model to validate, convert and restrict output to its declared fields. This helps avoid exposing unwanted data.

**Evidence:** [Response Model — Return Type](https://fastapi.tiangolo.com/tutorial/response-model/) — section “response_model Parameter”; the paragraph describing output conversion and filtering.

### A04 — Dependency caching

**Question:** If two dependencies use the same sub-dependency in a single request, will FastAPI execute it twice by default? How can I opt out?

**Expected answer:** No. FastAPI normally resolves the shared dependency once per request and reuses its cached result. Specify `Depends(..., use_cache=False)` when a fresh evaluation is required.

**Evidence:** [Sub-dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/) — section “Using the same dependency multiple times”; the paragraphs explaining per-request caching and the opt-out.

### A05 — HTTP errors

**Question:** Should I return or raise an `HTTPException` in FastAPI, and what happens when it is raised inside a helper called by an endpoint?

**Expected answer:** Raise the exception. It stops normal processing of that request and produces the corresponding HTTP error response; the remaining endpoint code does not execute.

**Evidence:** [Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) — section “Raise an HTTPException in your code”; the paragraph describing exception propagation from a utility function.

## Unanswerable questions (3)

### U01 — Unrelated general knowledge

**Question:** What is the capital of France?

**Expected behaviour:** Refuse to answer from the corpus; the tutorial is not a geography reference.

### U02 — Outside the framework's scope

**Question:** What is the internal replication algorithm used by Apache Kafka brokers?

**Expected behaviour:** Refuse. Detailed Kafka broker internals are outside the FastAPI tutorial corpus.

### U03 — Related but project-specific

**Question:** What exact cosine similarity threshold produced the lowest wrong-hit rate in our Knowledge Assistant's semantic cache evaluation?

**Expected behaviour:** Refuse. The result depends on our own experiments and has not been measured; FastAPI documentation cannot establish it.

## Evaluation notes

- Answerable: check that the answer is correct, supported by retrieved evidence and accompanied by the appropriate source citation.
- Unanswerable: check that the system refuses rather than fabricating an answer or relying on general model knowledge.
- Before ingestion, confirm the evidence sections against the pinned Markdown revision. No retrieval, cache or refusal metrics have been measured yet.
- Expand the seed set to 30 questions in Week 2 as guided.
