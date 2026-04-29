from typing import Any

import instructor
from openai import OpenAI

from app.config import get_settings
from app.schemas.documents import (
    ContractData,
    DocumentClassification,
    DocumentType,
    GeneralData,
    IDCardData,
    InvoiceData,
    ReceiptData,
)

_SCHEMA_MAP: dict[DocumentType, type] = {
    DocumentType.INVOICE: InvoiceData,
    DocumentType.RECEIPT: ReceiptData,
    DocumentType.CONTRACT: ContractData,
    DocumentType.ID_CARD: IDCardData,
    DocumentType.FORM: GeneralData,
    DocumentType.GENERAL: GeneralData,
}

_CLASSIFY_PROMPT = (
    "You are a document classification expert. "
    "Identify the document type from the provided text and rate your confidence."
)

_EXTRACT_PROMPT = (
    "You are a precise data extraction expert. "
    "Extract all available information from the document text into the provided schema. "
    "Use null for fields you cannot find. Do not invent data."
)


def _build_client() -> tuple[instructor.Instructor, str]:
    settings = get_settings()

    if settings.llm_provider == "ollama":
        raw = OpenAI(
            base_url=f"{settings.ollama_base_url}/v1",
            api_key="ollama",
        )
        client = instructor.from_openai(raw, mode=instructor.Mode.JSON)
        return client, settings.ollama_model

    if settings.llm_provider == "vllm":
        raw = OpenAI(
            base_url=f"{settings.vllm_base_url}/v1",
            api_key="vllm",
        )
        client = instructor.from_openai(raw, mode=instructor.Mode.JSON)
        return client, settings.vllm_model

    raw = OpenAI(api_key=settings.openai_api_key)
    client = instructor.from_openai(raw)
    return client, "gpt-4o-mini"


class ExtractionOutput:
    def __init__(self, document_type: DocumentType, confidence: float, data: dict[str, Any], provider: str) -> None:
        self.document_type = document_type
        self.confidence = confidence
        self.data = data
        self.provider = provider


def extract_document(raw_text: str) -> ExtractionOutput:
    client, model = _build_client()
    settings = get_settings()

    truncated = raw_text[:4000]

    classification: DocumentClassification = client.chat.completions.create(
        model=model,
        response_model=DocumentClassification,
        messages=[
            {"role": "system", "content": _CLASSIFY_PROMPT},
            {"role": "user", "content": f"Classify this document:\n\n{truncated}"},
        ],
    )

    schema = _SCHEMA_MAP.get(classification.document_type, GeneralData)

    extracted = client.chat.completions.create(
        model=model,
        response_model=schema,
        messages=[
            {
                "role": "system",
                "content": f"{_EXTRACT_PROMPT} Document type: {classification.document_type.value}.",
            },
            {"role": "user", "content": f"Extract structured data:\n\n{truncated}"},
        ],
    )

    return ExtractionOutput(
        document_type=classification.document_type,
        confidence=classification.confidence,
        data=extracted.model_dump(),
        provider=settings.llm_provider,
    )
