# Lex Harvester

A web application for harvesting and analyzing legal statutes using AI-powered extraction and semantic search. Built for the EvenUp x OpenClaw hackathon.

## Features

- **Statute Corpus Pipeline**: Automated fetching and parsing of legal statutes from various jurisdictions (CA, NY, TX, etc.)
- **AI-Powered Extraction**: Uses Claude for structured data extraction from legal texts
- **Semantic Search**: Local embeddings for fast, relevant statute searches
- **Web UI**: Modern React interface for browsing statutes, uploading documents, and chatting with AI
- **File Upload**: Support for PDF and DOCX files with text extraction
- **API Backend**: FastAPI server providing REST endpoints for all functionality

## Prerequisites

- Python 3.8+ with `uv` package manager
- Node.js 18+ with `bun` package manager
- Anthropic API key (for Claude AI)

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/FouzanAbdullah/lexharvester-hackathon.git
   cd lexharvester-hackathon
   ```

2. **Set up Python environment:**
   ```bash
   uv sync
   ```

3. **Set up frontend dependencies:**
   ```bash
   cd frontend
   bun install
   cd ..
   ```

## Setup

1. **Configure environment variables:**
   Create a `.env` file in the root directory:
   ```bash
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   ```

2. **Test the setup:**
   ```bash
   uv run python test_claude.py
   ```
   This should output "setup works" if your API key is valid.

## Running the Application

1. **Start the backend API server:**
   ```bash
   uv run uvicorn api.main:app --reload --port 8000
   ```

2. **Start the frontend development server:**
   ```bash
   cd frontend
   bun run dev
   ```

3. **Open your browser:**
   Navigate to `http://localhost:3000` to access the Lex Harvester web interface.

## Usage

### Web Interface
- **Browse Statutes**: View and search through legal statutes by jurisdiction
- **Upload Files**: Upload PDF or DOCX files for text extraction and analysis
- **AI Chat**: Ask questions about uploaded documents or statutes using the integrated chat feature
- **Semantic Search**: Find relevant statutes using natural language queries

### API Endpoints
- `GET /api/statutes` - List available statutes
- `GET /api/search?q=query` - Search statutes semantically
- `POST /api/chat` - Chat with AI about statutes/documents
- `POST /api/upload` - Upload and process documents
- `GET /api/uploads` - List uploaded files
- `DELETE /api/uploads/{id}` - Delete uploaded files

### Command Line Tools
- **Run full pipeline test:**
  ```bash
  uv run python pipeline_example.py
  ```

- **Fetch and parse statutes:**
  ```bash
  # Fetch raw data
  uv run python -m ingest.sources.ca_leginfo_pages
  uv run python -m ingest.sources.ny_public_law
  uv run python -m ingest.sources.tx_public_law

  # Parse to JSON
  uv run python -m ingest.parsers.run_ca_leginfo
  uv run python -m ingest.parsers.run_public_law -j NY
  uv run python -m ingest.parsers.run_public_law -j TX

  # Consolidate
  uv run python -m ingest.parsers.consolidate_jsonl
  ```

## Project Structure

```
lexharvester/
├── api/                    # FastAPI backend
├── frontend/               # React web UI
├── ingest/                 # Data ingestion pipeline
├── store/                  # Database and storage
├── extract/                # AI extraction tools
├── search/                 # Semantic search
├── data/                   # Raw and parsed data
├── scripts/                # Utility scripts
└── demo/                   # Legacy demo UI
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is part of the EvenUp x OpenClaw hackathon. See individual files for licensing information.

## Local Postgres (pgvector)

This repo includes a local Postgres setup that auto-initializes your schema:
- `store/schema_postgres.sql` (tables + indexes)
- `docker-compose.postgres.yml` (local DB service)

Start local Postgres:
```bash
docker compose -f docker-compose.postgres.yml up -d
```

Set DSN and load statutes into `statutes`:
```bash
export POSTGRES_DSN="postgresql://postgres:postgres@localhost:5432/hackathon"
uv run python scripts/load_released_set.py
```

Run API (it will read statutes from Postgres when `POSTGRES_DSN` is set):
```bash
uv run uvicorn api.main:app --reload --port 8000
```

Stop local Postgres:
```bash
docker compose -f docker-compose.postgres.yml down
```

## Key design decisions

**Why source quotes are mandatory.** The hackathon rule is "no fabrication, must
trace to public sources." Every extraction schema inherits from `SourceTracked`
which requires a `source_quote` field. The `extract.llm` module verifies that
the quoted text actually appears in the source document before accepting the
extraction. Hallucinated quotes are silently dropped.

**Why local embeddings.** The semantic search uses
`sentence-transformers/all-MiniLM-L6-v2` which runs on your laptop with no API
calls. Embedding 10k chunks costs nothing in API budget and works offline.

**Why SQLite.** At hackathon scale (~100k chunks max), SQLite + numpy is faster
than spinning up Postgres + pgvector. One file. No services to run.

**Why tool use over JSON prompting.** Claude's tool use mode is dramatically
more reliable for structured extraction. Pydantic validates the output;
malformed responses are rejected.

**Why filesystem as the contract between fetchers and parsers.** Each layer
in `ingest/` writes to disk and the next layer reads from disk. Fetchers
don't import parsers; parsers don't import fetchers. This means you can
re-run any layer independently, mix and match sources, and recover from a
killed run without losing state.

## Quick reference

```python
# Statutes (the unified corpus)
from ingest.parsers import StatuteSection, parse_section_html, parse_public_law_html
# Or just read data/parsed/jsonl/<juris>/<CODE>.jsonl directly

# Generic scrape
from ingest.scrape import fetch, fetch_many, fetch_bytes
from ingest.courtlistener import search_opinions, fetch_opinion
from ingest.parse_pdf import extract_text, extract_full_text

# Store
from store.db import Database
db = Database("hackathon.db")
db.init_schema()

# Extract
from extract.llm import extract, extract_many
from extract.schemas import CaseMetadata, Verdict, DocketEntry, Attorney
result = extract(text, Verdict, "Extract the verdict.")

# Search
from search.semantic import SemanticIndex
idx = SemanticIndex(db)
idx.index_document(doc_id, text)
hits = idx.search("query text", top_k=10)

# Demo (React UI — preferred)
# Terminal 1: uv run uvicorn api.main:app --reload --port 8000
# Terminal 2: cd frontend && bun install && bun run dev

# Demo (legacy Streamlit)
# uv run streamlit run demo/app.py
```

## What's NOT here (and why)

- **No agentic framework.** If you need agents, build them on the day with
  raw `asyncio.gather` and direct Anthropic SDK calls. LangGraph/CrewAI/etc
  will cost more time than they save in 6.5 hours.

- **No Playwright browser pre-installed.** 80% of likely sources are JSON APIs
  or static HTML. If you hit a JS-heavy site, install Chromium in 60 seconds:
  `uv run playwright install chromium`. (We tried Playwright for FindLaw —
  Cloudflare blocked us anyway. `public.law` works without a browser.)

- ~~**No frontend build system.**~~ — superseded. The repo now ships with
  `frontend/` (React + Vite + shadcn/ui via [case-compass]). Streamlit demo
  remains under `demo/` if you'd rather skip Bun.

  [case-compass]: https://github.com/FouzanAbdullah/case-compass

- **No vector database.** SQLite + brute-force cosine is fine at this scale.
