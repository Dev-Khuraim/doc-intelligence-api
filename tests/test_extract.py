import io
from unittest.mock import MagicMock, patch

from app.services.extractor import ExtractionOutput
from app.schemas.documents import DocumentType


def test_extract_unsupported_format(client):
    r = client.post(
        "/api/v1/extract",
        files={"file": ("test.xyz", b"data", "application/octet-stream")},
    )
    assert r.status_code == 400
    assert "Unsupported file type" in r.json()["detail"]


def test_extract_no_file(client):
    r = client.post("/api/v1/extract")
    assert r.status_code == 422


def test_extract_pdf_success(client):
    mock_text = "INVOICE\nVendor: Acme Corp\nTotal: $500.00\nDate: 2024-01-15"
    mock_result = ExtractionOutput(
        document_type=DocumentType.INVOICE,
        confidence=0.95,
        data={"vendor_name": "Acme Corp", "total": 500.0, "invoice_date": "2024-01-15"},
        provider="openai",
    )

    with (
        patch("app.routers.extract.extract_text", return_value=mock_text),
        patch("app.routers.extract.extract_document", return_value=mock_result),
    ):
        fake_pdf = b"%PDF-1.4 fake content"
        r = client.post(
            "/api/v1/extract",
            files={"file": ("invoice.pdf", io.BytesIO(fake_pdf), "application/pdf")},
        )

    assert r.status_code == 200
    body = r.json()
    assert body["document_type"] == "invoice"
    assert body["confidence"] == 0.95
    assert body["extracted_data"]["vendor_name"] == "Acme Corp"
    assert body["processing_time_ms"] >= 0


def test_extract_empty_ocr_result(client):
    with patch("app.routers.extract.extract_text", return_value="   "):
        r = client.post(
            "/api/v1/extract",
            files={"file": ("blank.pdf", io.BytesIO(b"%PDF"), "application/pdf")},
        )
    assert r.status_code == 422
    assert "No text" in r.json()["detail"]
