import io
from pathlib import Path

import pdfplumber
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image

SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}
SUPPORTED_DOC_EXTENSIONS = {".pdf"}
ALL_SUPPORTED_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS | SUPPORTED_DOC_EXTENSIONS

_TESSERACT_CONFIG = "--oem 3 --psm 6"
_SCANNED_TEXT_THRESHOLD = 50  # chars — below this, assume scanned PDF


def _ocr_image(image: Image.Image) -> str:
    return pytesseract.image_to_string(image, config=_TESSERACT_CONFIG)


def _extract_from_image_bytes(file_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(file_bytes))
    return _ocr_image(image).strip()


def _extract_from_pdf(file_bytes: bytes) -> str:
    # Try native text extraction first (faster, for digital PDFs)
    text_parts: list[str] = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    native_text = "\n".join(text_parts).strip()

    if len(native_text) >= _SCANNED_TEXT_THRESHOLD:
        return native_text

    # Fall back to OCR for scanned PDFs
    images = convert_from_bytes(file_bytes, dpi=300)
    ocr_parts = [_ocr_image(img) for img in images]
    return "\n".join(ocr_parts).strip()


def extract_text(file_bytes: bytes, filename: str) -> str:
    ext = Path(filename).suffix.lower()

    if ext == ".pdf":
        return _extract_from_pdf(file_bytes)
    elif ext in SUPPORTED_IMAGE_EXTENSIONS:
        return _extract_from_image_bytes(file_bytes)

    raise ValueError(f"Unsupported file type '{ext}'. Supported: {', '.join(ALL_SUPPORTED_EXTENSIONS)}")
