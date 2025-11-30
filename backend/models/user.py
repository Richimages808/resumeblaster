"""
User-related Pydantic models for validation.
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration."""
    USER = "user"
    TALENT = "talent"
    CLIENT = "client"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class UserStatus(str, Enum):
    """User account status."""
    PENDING = "pending"
    APPROVED = "approved"
    SUSPENDED = "suspended"
    REJECTED = "rejected"


class UserBase(BaseModel):
    """Base user model with common fields."""
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    phone: Optional[str] = Field(None, pattern=r'^\+?1?\d{9,15}$')
    
    class Config:
        from_attributes = True


class UserCreate(UserBase):
    """Model for creating a new user."""
    password: str = Field(..., min_length=8)
    
    @validator('password')
    def validate_password(cls, v):
        """Ensure password meets security requirements."""
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserUpdate(BaseModel):
    """Model for updating user information."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    phone: Optional[str] = Field(None, pattern=r'^\+?1?\d{9,15}$')
    profile_image_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class UserResponse(UserBase):
    """Model for user response data."""
    uid: str
    role: UserRole
    status: UserStatus
    created_at: datetime
    updated_at: datetime
    profile_image_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class TalentProfileBase(BaseModel):
    """Base talent profile model."""
    bio: str = Field(..., min_length=10, max_length=1000)
    categories: list[str] = Field(..., min_items=1, max_items=5)
    
    @validator('categories')
    def validate_categories(cls, v):
        """Ensure categories are valid."""
        valid_categories = [
            'model', 'photographer', 'hair_stylist', 'makeup_artist',
            'wardrobe_stylist', 'photo_assistant', 'digital_tech',
            'prop_stylist', 'set_designer', 'lighting_technician',
            'videographer', 'retoucher', 'art_director', 'producer',
            'location_scout'
        ]
        for category in v:
            if category not in valid_categories:
                raise ValueError(f'Invalid category: {category}')
        return v


class Location(BaseModel):
    """Location model."""
    city: str
    state: str
    coordinates: Optional[dict] = None  # {lat: float, lng: float}


class Rates(BaseModel):
    """Talent rates model."""
    hourly: Optional[float] = Field(None, ge=0)
    daily: Optional[float] = Field(None, ge=0)
    negotiable: bool = True


class TalentProfileCreate(TalentProfileBase):
    """Model for creating talent profile."""
    location: Location
    rates: Rates
    availability: Optional[list[str]] = []  # List of available dates


class TalentProfileUpdate(BaseModel):
    """Model for updating talent profile."""
    bio: Optional[str] = Field(None, min_length=10, max_length=1000)
    categories: Optional[list[str]] = Field(None, min_items=1, max_items=5)
    location: Optional[Location] = None
    rates: Optional[Rates] = None
    availability: Optional[list[str]] = None


class TalentProfileResponse(TalentProfileBase):
    """Model for talent profile response."""
    location: Location
    rates: Rates
    availability: list[str]
    portfolio_id: Optional[str] = None
    stats: dict  # {total_shoots, total_earnings, rating}
    
    class Config:
        from_attributes = True


class ClientType(str, Enum):
    """Client type enumeration."""
    BUSINESS = "business"
    INDIVIDUAL = "individual"


class ClientProfileCreate(BaseModel):
    """Model for creating client profile."""
    client_type: ClientType
    company_name: Optional[str] = None
    ein: Optional[str] = None  # For business clients
    
    @validator('company_name')
    def validate_company_name(cls, v, values):
        """Ensure company name is provided for business clients."""
        if values.get('client_type') == ClientType.BUSINESS and not v:
            raise ValueError('Company name required for business clients')
        return v


class ClientProfileResponse(BaseModel):
    """Model for client profile response."""
    client_type: ClientType
    company_name: Optional[str] = None
    ein: Optional[str] = None
    verified: bool
    verification_date: Optional[datetime] = None
    verification_method: Optional[str] = None
    background_check_status: str
    stats: dict  # {total_bookings, total_spent, rating}
    
    class Config:
        from_attributes = True


class TalentApplicationRequest(BaseModel):
    """Model for talent application submission."""
    talent_profile: TalentProfileCreate
    portfolio_items: Optional[list[dict]] = []  # Initial portfolio items


class UserApprovalRequest(BaseModel):
    """Model for approving/rejecting users."""
    status: UserStatus
    reason: Optional[str] = None  # Reason for rejection
    
    @validator('status')
    def validate_status(cls, v):
        """Ensure status is valid for approval."""
        if v not in [UserStatus.APPROVED, UserStatus.REJECTED]:
            raise ValueError('Status must be APPROVED or REJECTED')
        return v
