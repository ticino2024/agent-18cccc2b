# E-Commerce LangChain Agent

Production-ready FastAPI backend that combines traditional e-commerce workflows (catalog, carts, inventory, orders, payments) with a LangChain-powered conversational agent. The agent uses GPT-4 (or Claude) plus a Chroma vector store for retrieval-augmented responses, tool/function calling, and per-user conversation memory.

## Features
- JWT-secured FastAPI API with CRUD for products, carts, orders, and payments
- LangChain agent with tool calling, RAG via Chroma, streaming responses, and memory
- PostgreSQL (async SQLAlchemy) persistence with automatic schema creation
- Configurable via environment variables / `.env`
- Comprehensive pytest suite with fake LLM + SQLite harness
- Dockerfile & docker-compose for one-command local deployment

## Getting Started
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env  # update secrets + OpenAI/Anthropic keys
uvicorn app.main:app --reload
```

### Environment Variables
Key values (see `.env.example` for full list):
- `DATABASE_URL`: Async SQLAlchemy URL (default points at dockerized Postgres)
- `JWT_SECRET_KEY`: Secret used to sign access tokens
- `LLM_PROVIDER` / `LLM_MODEL`: `openai` or `anthropic`, e.g. `gpt-4o-mini`
- `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`: Provider credentials
- `ENABLE_FAKE_LLM=true`: Optional for offline/testing runs
- `CHROMA_PERSIST_DIR`: Directory used by the vector store

### Docker
```bash
docker compose up --build
# API available at http://localhost:8000/api/docs
```

## Testing
```bash
pytest
```
Tests automatically point to SQLite, use the fake LLM, and isolate vector-store state.

## API Overview
- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- `/api/products` CRUD (requires JWT for mutating endpoints)
- `/api/cart` add/list, `/api/cart/checkout`
- `/api/orders` list + `/api/orders/{id}/pay`
- `/api/agent/query` standard responses, `/api/agent/stream` streaming text/plain

OpenAPI docs live at `/api/docs` once the server is running.

