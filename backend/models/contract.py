"""
Contract-related Pydantic models for validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ContractStatus(str, Enum):
    """Contract status enumeration."""
    DRAFT = "draft"
    PENDING_SIGNATURE = "pending_signature"
    SIGNED = "signed"
    EXPIRED = "expired"


class ContractType(str, Enum):
    """Contract type enumeration."""
    USAGE_AGREEMENT = "usage_agreement"
    MODEL_RELEASE = "model_release"
    NDA = "nda"


class SignatureRequest(BaseModel):
    """Model for signature request."""
    signer_id: str
    signer_name: str
    signer_email: str
    signer_role: str  # talent, client, etc.


class ContractCreate(BaseModel):
    """Model for creating a contract."""
    booking_id: str
    contract_type: ContractType
    terms: str = Field(..., min_length=10)
    usage_rights: Optional[str] = None
    signature_requests: List[SignatureRequest] = Field(..., min_items=1)


class ContractResponse(BaseModel):
    """Model for contract response data."""
    contract_id: str
    booking_id: str
    contract_type: ContractType
    status: ContractStatus
    terms: str
    usage_rights: Optional[str] = None
    created_at: datetime
    signed_at: Optional[datetime] = None
    signatures: List[dict]  # {signer_id, signed_at, signature_url}
    document_url: Optional[str] = None
    
    class Config:
        from_attributes = True
