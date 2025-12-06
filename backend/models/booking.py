"""
Booking-related Pydantic models for validation.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime, date
from enum import Enum


class BookingStatus(str, Enum):
    """Booking status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"


class BookingBudget(BaseModel):
    """Booking budget breakdown."""
    total: float = Field(..., gt=0)
    upfront_percentage: int = Field(25, ge=10, le=50)
    escrow_amount: float = Field(..., ge=0)
    remaining_amount: float = Field(..., ge=0)
    platform_fee: float = Field(..., ge=0)
    talent_payout: float = Field(..., ge=0)


class Location(BaseModel):
    """Location model for bookings."""
    address: str
    city: str
    state: str
    zip_code: Optional[str] = None
    coordinates: Optional[dict] = None  # {lat: float, lng: float}



class UsageRights(BaseModel):
    """Usage rights for the booking."""
    duration: str
    territory: str
    media: List[str]



class Signature(BaseModel):
    """Digital signature model."""
    signed_by_client: bool = True
    client_signature_text: str
    client_signed_at: datetime
    client_ip_address: str
    agreement_version: str = "1.0"
    agreement_pdf_url: Optional[str] = None


class BookingCreate(BaseModel):
    """Model for creating a new booking."""
    talent_ids: List[str] = Field(..., min_items=1)
    shoot_date: date
    location: Location
    usage_rights: Optional[UsageRights] = None
    signature: Optional[Signature] = None
    total_budget: float = Field(..., gt=0)

    upfront_percentage: int = Field(25, ge=10, le=50)
    payment_terms: int = Field(30, description="Payment terms in days")
    description: Optional[str] = Field(None, max_length=2000)
    
    @validator('payment_terms')
    def validate_payment_terms(cls, v):
        """Ensure payment terms are valid."""
        if v not in [30, 60, 90]:
            raise ValueError('Payment terms must be 30, 60, or 90 days')
        return v
    
    @validator('shoot_date')
    def validate_shoot_date(cls, v):
        """Ensure shoot date is in the future."""
        if v < date.today():
            raise ValueError('Shoot date must be in the future')
        return v


class BookingResponse(BaseModel):
    """Model for booking response data."""
    booking_id: str
    client_id: str
    talent_ids: List[str]
    status: BookingStatus
    shoot_date: date
    location: Location
    usage_rights: Optional[UsageRights] = None
    signature: Optional[Signature] = None
    budget: BookingBudget
    payment_terms: int
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    call_sheet_url: Optional[str] = None
    contract_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class TalentBookingResponse(str, Enum):
    """Talent response to booking request."""
    ACCEPT = "accept"
    DECLINE = "decline"
    NEGOTIATE = "negotiate"


class BookingNegotiation(BaseModel):
    """Model for booking negotiation."""
    response_type: TalentBookingResponse
    counter_offer: Optional[float] = Field(None, gt=0)
    message: Optional[str] = Field(None, max_length=500)
    
    @validator('counter_offer')
    def validate_counter_offer(cls, v, values):
        """Ensure counter offer is provided when negotiating."""
        if values.get('response_type') == TalentBookingResponse.NEGOTIATE and not v:
            raise ValueError('Counter offer required when negotiating')
        return v


class BookingUpdate(BaseModel):
    """Model for updating booking details."""
    shoot_date: Optional[date] = None
    location: Optional[Location] = None
    description: Optional[str] = Field(None, max_length=2000)
    
    @validator('shoot_date')
    def validate_shoot_date(cls, v):
        """Ensure shoot date is in the future."""
        if v and v < date.today():
            raise ValueError('Shoot date must be in the future')
        return v


class ShootDetails(BaseModel):
    """Detailed shoot information."""
    call_time: str
    duration_hours: float = Field(..., gt=0)
    special_instructions: Optional[str] = None
    equipment_needed: Optional[List[str]] = []
    wardrobe_requirements: Optional[str] = None
    
    class Config:
        from_attributes = True
