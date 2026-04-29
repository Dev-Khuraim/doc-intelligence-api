# Document Intelligence API

[![CI](https://github.com/YOUR_USERNAME/doc-intelligence-api/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/doc-intelligence-api/actions)
[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker)](https://hub.docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Upload any document → get clean, structured JSON back. No templates. No regex. Pure AI.

A production-ready REST API that combines **OCR** with **LLM-powered extraction** to turn unstructured documents — invoices, receipts, contracts, IDs — into structured data your application can use.

---

## What it does

```
PDF / Image
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│  1. OCR Layer                                               │
│     • Digital PDFs  → pdfplumber (native text, fast)       │
│     • Scanned PDFs  → pdf2image + Tesseract (fallback)     │
│     • Images        → Tesseract OCR                        │
└────────────────────────┬────────────────────────────────────┘
                         │  raw text
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  2. LLM Extraction Layer (instructor + Pydantic)            │
│     • Step 1: Classify document type                        │
│     • Step 2: Extract typed schema (invoice/receipt/etc.)  │
│     • Supports: OpenAI GPT-4o-mini  OR  local Ollama        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
              Structured JSON response
```

---

## Supported document types

| Type       | Fields extracted                                                  |
|------------|-------------------------------------------------------------------|
| Invoice    | vendor, invoice #, date, line items, subtotal, tax, total        |
| Receipt    | merchant, date, items, total, payment method                     |
| Contract   | parties, dates, obligations, governing law                       |
| ID Card    | name, DOB, ID number, nationality, expiry                        |
| Form       | key-value fields, summary                                        |
| General    | title, entities, dates, key fields                               |

---

## Quick start

### Option A — Docker (recommended)

```bash
git clone https://github.com/YOUR_USERNAME/doc-intelligence-api
cd doc-intelligence-api

cp .env.example .env
# Edit .env → add your OPENAI_API_KEY

docker compose up --build
```

API is live at `http://localhost:8000` · Docs at `http://localhost:8000/docs`

### Option B — Local Ollama (no API key needed)

```bash
# 1. Pull a model
ollama pull llama3.2

# 2. Set env
cp .env.example .env
# In .env: LLM_PROVIDER=ollama

# 3. Start
docker compose up --build
```

### Option C — Local vLLM (chandra ocr)

```bash
# 1. Ensure vLLM is running locally, e.g., on port 8001
# 2. Set env
cp .env.example .env
# In .env:
# LLM_PROVIDER=vllm
# VLLM_BASE_URL=http://localhost:8001
# VLLM_MODEL="chandra ocr"

# 3. Start
docker compose up --build
```

### Option D — Python (no Docker)

```bash
# System deps
sudo apt-get install tesseract-ocr poppler-utils   # Linux
brew install tesseract poppler                      # macOS

pip install -r requirements.txt
cp .env.example .env && nano .env

uvicorn app.main:app --reload
```

---

## API usage

### Extract a document

```bash
curl -X POST http://localhost:8000/api/v1/extract \
  -F "file=@invoice.pdf"
```

**Response:**
```json
{
  "document_type": "invoice",
  "confidence": 0.97,
  "extracted_data": {
    "vendor_name": "Acme Corp",
    "invoice_number": "INV-2024-0042",
    "invoice_date": "2024-01-15",
    "line_items": [
      { "description": "Software License", "quantity": 1, "unit_price": 499.0, "total": 499.0 }
    ],
    "tax": 49.9,
    "total": 548.9,
    "currency": "USD"
  },
  "processing_time_ms": 1843.2,
  "llm_provider": "openai"
}
```

### Python SDK example

```python
import httpx

with open("receipt.jpg", "rb") as f:
    response = httpx.post(
        "http://localhost:8000/api/v1/extract",
        files={"file": ("receipt.jpg", f, "image/jpeg")},
    )

data = response.json()
print(f"Type: {data['document_type']} ({data['confidence']*100:.0f}% confidence)")
print(f"Total: {data['extracted_data'].get('total')}")
```

---

## Configuration

| Variable          | Default              | Description                              |
|-------------------|----------------------|------------------------------------------|
| `LLM_PROVIDER`    | `openai`             | `openai`, `ollama`, or `vllm`            |
| `OPENAI_API_KEY`  | —                    | Required when provider is `openai`       |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL                    |
| `OLLAMA_MODEL`    | `llama3.2`           | Any model pulled via `ollama pull`       |
| `VLLM_BASE_URL`   | `http://localhost:8001` | vLLM server URL                       |
| `VLLM_MODEL`      | `chandra ocr`        | Model hosted on vLLM                     |
| `MAX_FILE_SIZE_MB`| `10`                 | Upload size limit                        |

---

## Deploy to Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template)

1. Fork this repo
2. Connect to Railway → New Project → Deploy from GitHub
3. Add env var: `OPENAI_API_KEY`
4. Done — Railway auto-detects `railway.toml`

---

## Development

```bash
# Install dev deps
pip install -r requirements.txt pytest pytest-cov ruff

# Lint
ruff check app/ tests/

# Test
pytest tests/ -v --cov=app
```

---

## Project structure

```
doc-intelligence-api/
├── app/
│   ├── main.py              # FastAPI app + CORS
│   ├── config.py            # Pydantic settings
│   ├── routers/
│   │   └── extract.py       # POST /api/v1/extract
│   ├── services/
│   │   ├── ocr.py           # Tesseract + pdfplumber
│   │   └── extractor.py     # instructor + OpenAI/Ollama
│   └── schemas/
│       └── documents.py     # Pydantic output models
├── tests/
├── Dockerfile               # Multi-stage build
├── docker-compose.yml       # API + Ollama stack
├── railway.toml             # One-click Railway deploy
└── .github/workflows/ci.yml # Lint → Test → Docker build
```

---

## License

MIT © [YOUR_NAME](https://github.com/YOUR_USERNAME)
