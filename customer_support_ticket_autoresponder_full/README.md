# Customer Support Ticket Auto-Responder

A graduation-project prototype demonstrating ticket intake, heuristic ticket categorization, TF-IDF knowledge retrieval, grounded draft replies, ticket persistence, and human review.

## Features
- Web UI to submit support tickets
- Rule-based ticket categorization (prototype baseline)
- TF-IDF + cosine similarity retrieval over a sample knowledge base
- Safe fallback replies when no relevant knowledge is found
- Optional OpenAI-compatible Chat Completions API configuration
- SQLite ticket history and status updates
- Human review workflow; the prototype does not send customer messages
- API documentation at `/docs`

## Requirements
- Python 3.10+
- Internet only for installing packages or calling a hosted LLM API

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.

## Optional LLM API
Set environment variables before starting the app:
- `LLM_PROVIDER=api`
- `LLM_API_KEY=...`
- `LLM_BASE_URL=https://your-provider.example/v1`
- `LLM_MODEL=your-model-name`

The API integration expects an OpenAI-compatible `/chat/completions` endpoint. Never put real keys in source control. Without these settings, the app uses a deterministic retrieval-grounded fallback reply.

## Tests
```bash
pytest -q
```

## Limitations / academic notes
- The included knowledge base is synthetic demonstration data.
- Ticket classification is a keyword baseline, not a trained production model.
- TF-IDF is a lexical retrieval baseline; semantic embeddings and vector search are planned improvements.
- The API integration must be tested with the provider you choose.
- Confidence values are heuristic and must not be interpreted as calibrated probabilities.
- No automatic message delivery occurs; all drafts require human review.

## Suggested next steps
1. Create a labeled evaluation dataset for retrieval.
2. Compare TF-IDF with Sentence Transformers embeddings and FAISS/Chroma.
3. Add an optional local LLM runtime after checking your hardware.
4. Evaluate retrieval and answer quality, latency, and cost.
5. Add authentication, authorization, rate limiting, and privacy controls before any public deployment.
