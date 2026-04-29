from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.extract import router

app = FastAPI(
    title="Document Intelligence API",
    description=(
        "Extract structured data from any document — invoices, receipts, contracts, IDs — "
        "using OCR + LLM. Supports PDFs and images. Works with OpenAI or a local Ollama model."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/", include_in_schema=False)
def root():
    return {
        "service": "Document Intelligence API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
