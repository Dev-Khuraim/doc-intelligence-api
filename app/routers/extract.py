import time
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import get_settings
from app.schemas.documents import ExtractionResult
from app.services.extractor import extract_document
from app.services.ocr import ALL_SUPPORTED_EXTENSIONS, extract_text

router = APIRouter(prefix="/api/v1", tags=["Document Extraction"])


@router.post(
    "/extract",
    response_model=ExtractionResult,
    summary="Extract structured data from a document",
    description=(
        "Upload a PDF or image (PNG, JPG, TIFF, etc.). "
        "The API runs OCR on the file, classifies the document type, "
        "and extracts structured JSON using an LLM."
    ),
)
async def extract(file: UploadFile = File(..., description="PDF or image file to process")):
    settings = get_settings()

    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALL_SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(ALL_SUPPORTED_EXTENSIONS))}",
        )

    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > settings.max_file_size_mb:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f}MB). Maximum allowed: {settings.max_file_size_mb}MB.",
        )

    t0 = time.perf_counter()

    try:
        raw_text = extract_text(contents, file.filename or "upload")
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"OCR failed: {exc}") from exc

    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="No text could be extracted from the document.")

    try:
        result = extract_document(raw_text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LLM extraction failed: {exc}") from exc

    processing_ms = round((time.perf_counter() - t0) * 1000, 2)

    return ExtractionResult(
        document_type=result.document_type,
        confidence=result.confidence,
        raw_text=raw_text,
        extracted_data=result.data,
        processing_time_ms=processing_ms,
        llm_provider=result.provider,
    )


@router.get("/health", summary="Health check")
def health():
    return {"status": "healthy", "service": "doc-intelligence-api"}


@router.get("/supported-formats", summary="List supported file formats and document types")
def supported_formats():
    settings = get_settings()
    return {
        "file_formats": sorted(ALL_SUPPORTED_EXTENSIONS),
        "document_types": ["invoice", "receipt", "contract", "id_card", "form", "general"],
        "max_file_size_mb": settings.max_file_size_mb,
        "llm_provider": settings.llm_provider,
    }
