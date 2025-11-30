"""
Payment-related Pydantic models for validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class PaymentStatus(str, Enum):
    """Payment status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentType(str, Enum):
    """Payment type enumeration."""
    ESCROW = "escrow"
    FINAL = "final"
    REFUND = "refund"


class PaymentCreate(BaseModel):
    """Model for creating a payment."""
    booking_id: str
    amount: float = Field(..., gt=0)
    payment_type: PaymentType
    stripe_payment_method_id: Optional[str] = None


class PaymentResponse(BaseModel):
    """Model for payment response data."""
    payment_id: str
    booking_id: str
    amount: float
    payment_type: PaymentType
    status: PaymentStatus
    stripe_payment_intent_id: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class StripeConnectAccount(BaseModel):
    """Model for Stripe Connect account."""
    account_id: str
    user_id: str
    account_type: str  # express or custom
    charges_enabled: bool
    payouts_enabled: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
