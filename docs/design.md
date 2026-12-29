# Design: Knowledge Assistant

**Status:** Draft. FastAPI skeleton, health and ask endpoints, LLM provider abstraction, mock provider, factory and dependency injection are implemented in Sessions 1–3. The remaining architecture below is planned. Unmeasured results are marked **to be measured**.

## 1. Problem and goals

Build a question-answering service over a public document set. It should retrieve relevant evidence, answer with citations, refuse when evidence is weak, reuse answers for semantically similar questions, and record token usage and estimated cost.

Goals: grounded answers with traceable sources, low incorrect-cache-hit rates, predictable failure behaviour, and a maintainable architecture with measurable trade-offs.

## 2. Scope

**In:** Retrieval-Augmented Generation (RAG) using pgvector, source citations and refusals; semantic cache; evaluation of two chunk sizes and three cache thresholds; one tool-using agent mode (`search_docs`, maximum three steps); an MCP server; Redis token-bucket rate limiting per API key; token/cost logging; CI and Docker.

**Out:** Exact-match cache, circuit breaker, multi-provider fallback, reranking, hybrid search, LangChain/LangGraph, dashboards, load testing, multiple agents, fine-tuning and frontend.

## 2.1 Document corpus (Session 5)

- Chosen set: FastAPI English Tutorial – User Guide (including dependency and security subchapters).
- Source repository: https://github.com/fastapi/fastapi
- Markdown directory: https://github.com/fastapi/fastapi/tree/master/docs/en/docs/tutorial
- Published tutorial: https://fastapi.tiangolo.com/tutorial/
- License: MIT, verified against https://github.com/fastapi/fastapi/blob/master/LICENSE. Retain the copyright and full license notice when copying or redistributing the corpus.
- Size: approximately 50 tutorial pages, based on the published navigation; exact Markdown file count to be verified at ingestion.
- Scope: English tutorial pages only; exclude translations, advanced guide, API reference, other repository files and evaluation questions.
- In Week 2, record the Git commit SHA used for ingestion and verify the license and seed references at that revision. No ingestion has been performed yet.
- Evaluation seeds: `docs/seed_questions.md` (5 answerable, 3 unanswerable); expand to 30 in Week 2. Keep evaluation questions and expected answers out of the ingested corpus.

## 3. High-level design (target architecture)

```text
Client -> FastAPI -> Rate limiter (Redis)
                     |
                     v
             Embed question once
                     |
                     v
             Semantic cache (pgvector)
                | hit          | miss
                v              v
       Cached answer and    Retrieve top-k chunks
       stored citations         (pgvector)
                                  |
                          Evidence sufficient?
                           | no         | yes
                           v            v
                         Refuse     LLM provider
                                        |
                              Answer and citations
                                        |
                                Store in cache
```

Record usage in Postgres. Cache hits skip answer generation but still incur embedding work. Refusals do not require a generation call when the retrieval threshold is insufficient.

## 4. Key decisions

| Decision | Why | Alternative not chosen |
|---|---|---|
| pgvector in Postgres | One database for chunks, cache and usage logs; suitable for the initial project scale. | Dedicated vector database: additional infrastructure and integration complexity at this scale. |
| Reuse one question embedding | Avoids a duplicate embedding call and ensures consistent vectors for both lookups. | Embed the question separately for cache and retrieval. |
| Semantic cache only | Identical questions generally produce highly similar embeddings with the same model and preprocessing; one cache is simpler. | Exact-match cache plus semantic cache: more layers to maintain. |
| Cache TTL and clear on re-ingest | Limits answer staleness and invalidates cached answers when documents change. | No expiry or invalidation: risk of outdated answers. |
| Refuse when the best retrieved chunk falls below the similarity threshold | Prefer an explicit refusal over answering without adequate evidence. | Always answer, increasing the risk of unsupported claims. |
| LLM provider abstraction with MockProvider | Keeps application logic independent of vendor SDKs and supports deterministic, no-cost development and tests. | Call a specific LLM SDK directly from the route. |

Similarity is a heuristic, not proof that questions have the same meaning or that retrieved evidence is sufficient. Cache and refusal thresholds must be evaluated before selecting final values.

## 5. Failure policy

| Failure | Behaviour |
|---|---|
| Redis unavailable | Fail open: skip rate limiting and log a warning. Accept this availability-versus-abuse trade-off for the project; review before a public production deployment. |
| LLM unavailable | Retry once for transient failures, then return a clear error. Do not retry permanent authentication or invalid-request errors. |
| Postgres unavailable | Fail the request with a clear error; do not generate an ungrounded answer. |

## 6. Low-level design

- `LLMProvider` (ABC), `MockProvider`, and planned `ClaudeProvider` (Week 2): interchangeable strategies and vendor adapters.
- `LLMResult`: immutable dataclass for standardized provider results; `AskRequest` and `AskResponse`: Pydantic API contracts.
- `make_provider(settings)`: simple factory selecting only the configured implementation.
- `Depends(...)`: FastAPI dependency injection. Routes consume the abstraction instead of constructing a provider.
- `create_app()`: application factory; tests use fresh app instances, `dependency_overrides` and autospecced mocks of `LLMProvider`. The actual MockProvider is separately tested.
- Planned: repositories for chunk and cache access, keeping SQL out of API routes.

## 7. Data model (draft; finalise in Week 2)

- `chunks(id, doc_id, source, text, embedding vector(N), created_at)`
- `cache_entries(id, question, embedding vector(N), answer, sources, created_at, expires_at)`
- `usage_log(id, run_id, model, input_tokens, output_tokens, created_at)`

`N` is determined by the embedding model. Finalise cost calculation, pricing assumptions and how embedding usage/cache hits are represented when implementing usage logging.

## 8. Evaluation (to be measured in Week 4)

| Experiment | Metric | Result |
|---|---|---|
| Chunk size A | Retrieval quality | To be measured |
| Chunk size B | Retrieval quality | To be measured |
| Cache threshold T1 | Hit rate; wrong hits | To be measured |
| Cache threshold T2 | Hit rate; wrong hits | To be measured |
| Cache threshold T3 | Hit rate; wrong hits | To be measured |

Define a labelled question set and retrieval-quality metric before comparing configurations. For cache evaluation, distinguish hit rate (hits / requests) from wrong-hit rate (incorrect hits / hits). No measured results or thresholds are claimed yet.

## 9. Open questions

- Which embedding model and vector dimension?
- Which chunk sizes, top-k and retrieval-quality metric?
- Which cache similarity thresholds, TTL and refusal threshold?
- Which similarity metric and score direction (higher similarity versus lower distance)?
- How should citations be represented and token/cost usage be calculated?
