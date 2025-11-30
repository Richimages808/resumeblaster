"""
Dispute-related Pydantic models for validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class DisputeStatus(str, Enum):
    """Dispute status enumeration."""
    OPEN = "open"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class DisputeReason(str, Enum):
    """Dispute reason enumeration."""
    PAYMENT_NOT_RECEIVED = "payment_not_received"
    WORK_NOT_DELIVERED = "work_not_delivered"
    QUALITY_ISSUES = "quality_issues"
    CONTRACT_VIOLATION = "contract_violation"
    OTHER = "other"


class ResolutionAction(str, Enum):
    """Resolution action enumeration."""
    REFUND = "refund"
    PARTIAL_REFUND = "partial_refund"
    SUSPENSION = "suspension"
    WARNING = "warning"
    NO_ACTION = "no_action"


class DisputeCreate(BaseModel):
    """Model for creating a dispute."""
    booking_id: str
    reason: DisputeReason
    description: str = Field(..., min_length=10, max_length=1000)
    evidence_urls: Optional[list[str]] = []


class DisputeResolution(BaseModel):
    """Model for resolving a dispute."""
    action: ResolutionAction
    refund_amount: Optional[float] = Field(None, ge=0)
    suspension_days: Optional[int] = Field(None, ge=1, le=365)
    notes: str = Field(..., min_length=10, max_length=500)
