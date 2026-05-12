# Lex Harvester

AI-powered legal statute harvesting, semantic search, and document analysis platform built for the EvenUp x OpenClaw Hackathon.

🏆 **2nd Place Winner — EvenUp x OpenClaw Hackathon**

Lex Harvester helps developers, researchers, and legal professionals ingest public statutes, search legal text semantically, upload legal documents, and interact with legal corpora using AI-powered extraction workflows.

---

# Features

## Statute Corpus Pipeline

* Automated ingestion of legal statutes from multiple jurisdictions
* Supports California, New York, Texas, and extensible ingestion pipelines
* Modular fetch → parse → consolidate architecture

## AI-Powered Extraction

* Structured extraction using Anthropic Claude
* Pydantic-validated schemas
* Source-tracked outputs to reduce hallucinations
* Automatic source quote verification

## Semantic Search

* Local embedding generation using `sentence-transformers/all-MiniLM-L6-v2`
* Fast semantic retrieval without external vector APIs
* Offline-capable search indexing

## Modern Web Interface

* React + Vite frontend
* Browse statutes by jurisdiction
* Upload legal documents
* AI-assisted legal chat interface
* Semantic statute search

## File Upload Support

* PDF extraction
* DOCX extraction
* Upload management API

## Backend API

* FastAPI-based REST backend
* Search endpoints
* Upload endpoints
* Chat endpoints
* Statute browsing endpoints

---

# Demo

## Features Demonstrated

* Semantic statute search
* AI legal extraction
* Source-tracked outputs
* PDF/DOCX uploads
* AI-powered legal Q&A
* Cross-jurisdiction statute browsing

---

# Tech Stack

## Frontend

* React
* Vite
* TypeScript
* shadcn/ui

## Backend

* FastAPI
* Python
* Pydantic
* Anthropic Claude API

## Search & Storage

* SQLite
* PostgreSQL + pgvector
* sentence-transformers
* NumPy

---

# Project Architecture

```text
lexharvester/
├── api/                    # FastAPI backend
├── frontend/               # React web UI
├── ingest/                 # Data ingestion pipeline
├── store/                  # Database and storage
├── extract/                # AI extraction tools
├── search/                 # Semantic search
├── data/                   # Raw and parsed data
├── scripts/                # Utility scripts
└── demo/                   # Legacy Streamlit demo
```

---

# Installation

## Prerequisites

* Python 3.8+
* Node.js 18+
* uv package manager
* bun package manager
* Anthropic API key

---

# Clone Repository

```bash
git clone https://github.com/FouzanAbdullah/lexharvester.git
cd lexharvester
```

---

# Setup Python Environment

```bash
uv sync
```

---

# Setup Frontend

```bash
cd frontend
bun install
cd ..
```

---

# Configure Environment Variables

Create a `.env` file in the root directory:

```env
ANTHROPIC_API_KEY=your_api_key_here
```

---

# Verify Claude Setup

```bash
uv run python test_claude.py
```

Expected output:

```text
setup works
```

---

# Running the Application

## Start Backend

```bash
uv run uvicorn api.main:app --reload --port 8000
```

## Start Frontend

```bash
cd frontend
bun run dev
```

Open:

```text
http://localhost:8080
```

---

# API Endpoints

| Method | Endpoint              | Description             |
| ------ | --------------------- | ----------------------- |
| GET    | `/api/statutes`       | List statutes           |
| GET    | `/api/search?q=query` | Semantic statute search |
| POST   | `/api/chat`           | AI legal chat           |
| POST   | `/api/upload`         | Upload documents        |
| GET    | `/api/uploads`        | List uploaded files     |
| DELETE | `/api/uploads/{id}`   | Delete uploaded file    |

---

# Local PostgreSQL + pgvector Setup

Start PostgreSQL:

```bash
docker compose -f docker-compose.postgres.yml up -d
```

Set environment variable:

```bash
export POSTGRES_DSN="postgresql://postgres:postgres@localhost:5432/hackathon"
```

Load statutes:

```bash
uv run python scripts/load_released_set.py
```

Run API:

```bash
uv run uvicorn api.main:app --reload --port 8000
```

Stop PostgreSQL:

```bash
docker compose -f docker-compose.postgres.yml down
```

---

# Statute Ingestion Pipeline

## Fetch Raw Statutes

```bash
uv run python -m ingest.sources.ca_leginfo_pages
uv run python -m ingest.sources.ny_public_law
uv run python -m ingest.sources.tx_public_law
```

## Parse to JSON

```bash
uv run python -m ingest.parsers.run_ca_leginfo
uv run python -m ingest.parsers.run_public_law -j NY
uv run python -m ingest.parsers.run_public_law -j TX
```

## Consolidate Corpus

```bash
uv run python -m ingest.parsers.consolidate_jsonl
```

---

# Design Decisions

## Why Source Quotes Are Mandatory

Hackathon requirements emphasized traceability and preventing hallucinated legal outputs.

Every extraction schema inherits from `SourceTracked`, requiring:

* `source_quote`
* quote validation against original text
* rejection of unverifiable outputs

This ensures every extracted legal insight can be traced back to public source material.

---

## Why Local Embeddings

We use:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Benefits:

* No API costs
* Offline operation
* Fast local semantic retrieval
* Lightweight deployment

---

## Why SQLite

At hackathon scale:

* simple setup
* no external services
* fast enough for ~100k chunks
* portable single-file database

Optional PostgreSQL + pgvector support is included for scalability.

---

## Why Tool Use Instead of JSON Prompting

Claude tool use mode provides:

* more reliable structured outputs
* schema validation through Pydantic
* automatic malformed-response rejection

---

# Quick Reference

## Extraction

```python
from extract.llm import extract
from extract.schemas import Verdict

result = extract(text, Verdict, "Extract the verdict.")
```

---

## Semantic Search

```python
from search.semantic import SemanticIndex

idx = SemanticIndex(db)
hits = idx.search("query text", top_k=10)
```

---

## Database

```python
from store.db import Database

db = Database("hackathon.db")
db.init_schema()
```

---

# Contributors

Built at the EvenUp x OpenClaw Hackathon by:

* Fouzan Abdullah
* Aryaman Dhingra
* Hunain Adhikari
* Shiv Gupta
* Shayaan Shahid

Special thanks to EvenUp and the OpenClaw team for hosting the hackathon.

---

# License

This project was created for the EvenUp x OpenClaw Hackathon.

See individual files for licensing information.
