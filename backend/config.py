"""
Configuration module for the Talent Booking SaaS platform.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class."""
    
    # Firebase Configuration
    # Firebase Configuration
    FIREBASE_PROJECT_ID: str = os.getenv("APP_FIREBASE_PROJECT_ID", "")
    FIREBASE_SERVICE_ACCOUNT_PATH: str = os.getenv(
        "APP_FIREBASE_SERVICE_ACCOUNT_PATH", 
        "./firebase/service-account-key.json"
    )
    FIREBASE_STORAGE_BUCKET: str = os.getenv("APP_FIREBASE_STORAGE_BUCKET", "")
    
    # Stripe Configuration
    STRIPE_SECRET_KEY: str = os.getenv("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET: str = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    STRIPE_IDENTITY_ENABLED: bool = os.getenv("STRIPE_IDENTITY_ENABLED", "true").lower() == "true"
    
    # Email Configuration
    SENDGRID_API_KEY: str = os.getenv("SENDGRID_API_KEY", "")
    FROM_EMAIL: str = os.getenv("FROM_EMAIL", "noreply@talentbooking.com")

    # AI Configuration
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Application Configuration
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "https://virtualagency-22fda.web.app")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    # Auto-detect production if running in Cloud Functions (K_SERVICE or FUNCTION_NAME present)
    ENVIRONMENT: str = os.getenv(
        "ENVIRONMENT", 
        "production" if (os.getenv("K_SERVICE") or os.getenv("FUNCTION_NAME")) else "development"
    )
    PLATFORM_FEE_PERCENTAGE: int = int(os.getenv("PLATFORM_FEE_PERCENTAGE", "15"))
    
    # API Configuration
    API_VERSION: str = "v1"
    API_PREFIX: str = f"/api/{API_VERSION}"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "100"))
    ADMIN_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("ADMIN_RATE_LIMIT_PER_MINUTE", "1000"))
    
    # Payment Terms (days)
    PAYMENT_TERMS_OPTIONS: list[int] = [30, 60, 90]
    
    # Escrow Configuration
    DEFAULT_ESCROW_PERCENTAGE: int = 25
    MIN_ESCROW_PERCENTAGE: int = 10
    MAX_ESCROW_PERCENTAGE: int = 50
    
    # Tax Form Threshold (IRS requirement for 1099)
    TAX_FORM_THRESHOLD: int = 600
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate that all required configuration values are set.
        
        Returns:
            bool: True if configuration is valid, raises ValueError otherwise.
        """
        required_fields = [
            ("FIREBASE_PROJECT_ID", cls.FIREBASE_PROJECT_ID),
            ("FIREBASE_STORAGE_BUCKET", cls.FIREBASE_STORAGE_BUCKET),
            ("SECRET_KEY", cls.SECRET_KEY),
        ]
        
        # Only require Stripe keys in production
        if cls.ENVIRONMENT == "production":
            required_fields.extend([
                ("STRIPE_SECRET_KEY", cls.STRIPE_SECRET_KEY),
                ("SENDGRID_API_KEY", cls.SENDGRID_API_KEY),
            ])
        
        missing_fields = [field for field, value in required_fields if not value]
        
        if missing_fields:
            raise ValueError(
                f"Missing required configuration: {', '.join(missing_fields)}"
            )
        
        # Validate service account file exists only in development
        if cls.ENVIRONMENT != "production" and not Path(cls.FIREBASE_SERVICE_ACCOUNT_PATH).exists():
            raise ValueError(
                f"Firebase service account file not found: {cls.FIREBASE_SERVICE_ACCOUNT_PATH}"
            )
        
        return True
    
    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production environment."""
        return cls.ENVIRONMENT == "production"
    
    @classmethod
    def is_development(cls) -> bool:
        """Check if running in development environment."""
        return cls.ENVIRONMENT == "development"


# Create a singleton instance
config = Config()
