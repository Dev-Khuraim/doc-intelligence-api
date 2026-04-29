from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    INVOICE = "invoice"
    RECEIPT = "receipt"
    CONTRACT = "contract"
    ID_CARD = "id_card"
    FORM = "form"
    GENERAL = "general"


class LineItem(BaseModel):
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None


class InvoiceData(BaseModel):
    vendor_name: Optional[str] = None
    vendor_address: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    bill_to: Optional[str] = None
    line_items: list[LineItem] = []
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total: Optional[float] = None
    currency: Optional[str] = None


class ReceiptData(BaseModel):
    merchant_name: Optional[str] = None
    merchant_address: Optional[str] = None
    date: Optional[str] = None
    items: list[LineItem] = []
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total: Optional[float] = None
    payment_method: Optional[str] = None


class ContractData(BaseModel):
    contract_type: Optional[str] = None
    parties: list[str] = []
    effective_date: Optional[str] = None
    expiry_date: Optional[str] = None
    key_obligations: list[str] = []
    payment_terms: Optional[str] = None
    governing_law: Optional[str] = None


class IDCardData(BaseModel):
    full_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    id_number: Optional[str] = None
    nationality: Optional[str] = None
    expiry_date: Optional[str] = None
    issuing_authority: Optional[str] = None


class GeneralData(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    key_fields: dict[str, Any] = {}
    dates_mentioned: list[str] = []
    entities_mentioned: list[str] = []


class DocumentClassification(BaseModel):
    document_type: DocumentType
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


class ExtractionResult(BaseModel):
    document_type: DocumentType
    confidence: float = Field(ge=0.0, le=1.0)
    raw_text: str
    extracted_data: dict[str, Any]
    processing_time_ms: float
    llm_provider: str
