"""
Custom exception classes for the Talent Booking SaaS platform.
"""


class TalentBookingException(Exception):
    """Base exception class for all application exceptions."""
    
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(TalentBookingException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class AuthorizationError(TalentBookingException):
    """Raised when user doesn't have permission to access a resource."""
    
    def __init__(self, message: str = "Access denied"):
        super().__init__(message, status_code=403)


class ResourceNotFoundError(TalentBookingException):
    """Raised when a requested resource is not found."""
    
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} with ID '{identifier}' not found"
        super().__init__(message, status_code=404)


class ValidationError(TalentBookingException):
    """Raised when input validation fails."""
    
    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class ConflictError(TalentBookingException):
    """Raised when there's a conflict with existing data."""
    
    def __init__(self, message: str):
        super().__init__(message, status_code=409)


class PaymentError(TalentBookingException):
    """Raised when payment processing fails."""
    
    def __init__(self, message: str):
        super().__init__(message, status_code=402)


class RateLimitExceededError(TalentBookingException):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded. Please try again later."):
        super().__init__(message, status_code=429)


class ExternalServiceError(TalentBookingException):
    """Raised when an external service (Stripe, SendGrid, etc.) fails."""
    
    def __init__(self, service: str, message: str):
        full_message = f"{service} error: {message}"
        super().__init__(full_message, status_code=503)
