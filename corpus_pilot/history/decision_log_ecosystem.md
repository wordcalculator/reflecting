---
document_type: decision_log
stable_id: decision_log_ecosystem
trust: claude_draft
status: current
---

# Ecosystem Decision Log

## How To Read This Log

This log carries forward the technology decisions made during the Reflector build and records which of them still hold in Reflecting.

The dates in the original Reflector log conflict with the project history documents, so each date here is marked unconfirmed.

## Local Inference

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this April 2025, unconfirmed.
- **Decision:** The core reasoning runs on local models through Ollama, on the user's own hardware.
- **Rationale:** Sovereignty as architecture requires that queries and corpus content stay on the machine during operation.
- **Rejected alternatives:** Cloud inference services such as the OpenAI, Anthropic and HuggingFace inference APIs.
- **Revisit condition:** The original log rules out cloud inference for the core; the Witness and Claude's corpus drafting are designed exceptions recorded in the Reflecting decision log, not changes to this decision.

## Mistral 7B As Base Model

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this May 2025, unconfirmed.
- **Decision:** Mistral 7B is the base model for local generation and judging.
- **Rationale:** Mistral 7B gave the best balance of reasoning, instruction following and speed on the available hardware, and held posture under the command-ratio discipline.
- **Rejected alternatives:** LLaMA 2, Phi-2 and Gemma.
- **Revisit condition:** Revisit when a smaller model reaches equal quality on the same tasks.

## Vector Store

- **Status:** Superseded.
- **Decided:** ChromaDB was chosen during the Reflector build; the original log dates this May 2025, unconfirmed.
- **Decision:** The current vector store is Qdrant, used through LlamaIndex, which replaced ChromaDB during the Reflector base rebuild.
- **Rationale:** ChromaDB was first chosen as the simplest local store; the rebuild consolidated the tools on one shared retrieval base.
- **Rejected alternatives:** The original log rejected Qdrant for needing a separate server process; that objection was set aside in the rebuild.
- **Revisit condition:** Revisit if retrieval latency or reliability becomes a measured problem.

## Embedding Model

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this May 2025, unconfirmed.
- **Decision:** all-MiniLM-L6-v2 is the embedding model.
- **Rationale:** The model is small and fast on CPU, and the gap to larger models was judged small for plain-English corpus documents.
- **Rejected alternatives:** all-mpnet-base-v2, e5-small and bge-small-en.
- **Revisit condition:** The original revisit condition, a documented retrieval problem, was met in October 2026 when a coined term was missed; the response was section chunking and keyword search rather than a new model.

## Flask For Local APIs

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this May 2025, unconfirmed.
- **Decision:** Local API bridges and the Reflecting interface are built with Flask.
- **Rationale:** Flask is simple and predictable for one user making one or two requests at a time on the same machine.
- **Rejected alternatives:** FastAPI, Django and aiohttp.
- **Revisit condition:** Revisit if concurrent requests from several users become a requirement.

## PyQt6 For Harvester

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this June 2025, unconfirmed.
- **Decision:** Harvester is a PyQt6 desktop application.
- **Rationale:** PyQt6 keeps the ecosystem in one language and provides an embedded browser for the Browse tab.
- **Rejected alternatives:** Electron, Tauri, GTK, tkinter and wx.
- **Revisit condition:** Revisit if deployment to macOS or Windows becomes a priority.

## Sovereign Search

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this June 2025, unconfirmed.
- **Decision:** Web search goes through a self-hosted SearXNG instance, never directly to a search engine's API.
- **Rationale:** A local meta-search proxy strips identifying information and needs no API key.
- **Rejected alternatives:** The Google, Bing, DuckDuckGo and Brave search APIs.
- **Revisit condition:** The principle of a local search proxy is not revisable; the specific tool may be replaced.

## SQLite For The Record

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this June 2025, unconfirmed.
- **Decision:** The record is a single SQLite file; Reflecting's record lives at ~/reflecting/tangle/reflecting.db.
- **Rationale:** One process writes at a time, and SQLite needs no server and no extra dependencies.
- **Rejected alternatives:** PostgreSQL, MongoDB and DuckDB.
- **Revisit condition:** Revisit if several writers must write at once, or if query performance degrades at scale.

## One Source Of Truth For Corpus Originals

- **Status:** Current, with a change of location.
- **Decided:** Reflector build period; the original log dates this June 2025, unconfirmed.
- **Decision:** Corpus originals live in one place, now ~/reflector_unified/knowledge; the Reflecting reference tier holds reformatted copies that are checked word for word against those originals.
- **Rationale:** Separate corpora per tool drift apart; one origin with checked copies keeps every tool consistent.
- **Rejected alternatives:** A separate corpus per tool, and corpus federation.
- **Revisit condition:** Revisit when certified Reflecting documents replace the originals as the source of truth.

## Ollama Starts Without The Network

- **Status:** Current.
- **Decided:** Reflector build period; the original log dates this June 2025, unconfirmed.
- **Decision:** The Ollama service depends on the local filesystem being ready, not on the network being online.
- **Rationale:** A local inference service should keep running when the internet connection drops.
- **Rejected alternatives:** Depending on network-online.target.
- **Revisit condition:** None.

## Repo-Local Git Identity

- **Status:** Current.
- **Decided:** Reflecting build, October 2026.
- **Decision:** Commits in the Reflecting repository use a repo-local identity, Primary, with a local placeholder email.
- **Rationale:** Matty's real name and email stay out of the configuration and the history.
- **Rejected alternatives:** Using Matty's real name and email.
- **Revisit condition:** None.
