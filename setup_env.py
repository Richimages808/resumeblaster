"""
Environment Setup Script
Run this script to configure your .env file with the necessary credentials.
"""

import os
import secrets
from pathlib import Path

def create_env_file():
    """Create .env file with configuration."""
    
    env_path = Path(__file__).parent / '.env'
    
    print("=" * 70)
    print("🚀 Talent Booking SaaS - Environment Setup")
    print("=" * 70)
    print()
    
    # Check if .env already exists
    if env_path.exists():
        response = input("⚠️  .env file already exists. Overwrite? (y/n): ")
        if response.lower() != 'y':
            print("❌ Setup cancelled.")
            return
    
    print("📝 Let's configure your environment variables...")
    print()
    
    # Firebase Configuration
    print("--- FIREBASE CONFIGURATION ---")
    firebase_project_id = input("Firebase Project ID: ").strip()
    firebase_bucket = input(f"Firebase Storage Bucket [{firebase_project_id}.appspot.com]: ").strip()
    if not firebase_bucket:
        firebase_bucket = f"{firebase_project_id}.appspot.com"
    
    # Stripe Configuration
    print("\n--- STRIPE CONFIGURATION ---")
    print("✅ Publishable Key: pk_live_G5O7cnOmSWA6hJwLrAQ4V5oC (already configured)")
    stripe_secret = input("Stripe SECRET Key (sk_live_...): ").strip()
    
    # SendGrid Configuration
    print("\n--- SENDGRID CONFIGURATION ---")
    sendgrid_key = input("SendGrid API Key (SG....): ").strip()
    from_email = input("From Email (noreply@yourdomain.com): ").strip()
    
    # Generate SECRET_KEY
    print("\n--- APPLICATION CONFIGURATION ---")
    secret_key = secrets.token_urlsafe(32)
    print(f"✅ Generated SECRET_KEY: {secret_key}")
    
    environment = input("Environment (development/production) [production]: ").strip()
    if not environment:
        environment = "production"
    
    # Create .env content
    env_content = f"""# =============================================================================
# FIREBASE CONFIGURATION
# =============================================================================
FIREBASE_PROJECT_ID={firebase_project_id}
FIREBASE_SERVICE_ACCOUNT_PATH=./firebase/service-account-key.json
FIREBASE_STORAGE_BUCKET={firebase_bucket}

# =============================================================================
# STRIPE CONFIGURATION
# =============================================================================
STRIPE_PUBLISHABLE_KEY=pk_live_G5O7cnOmSWA6hJwLrAQ4V5oC
STRIPE_SECRET_KEY={stripe_secret}
STRIPE_WEBHOOK_SECRET=whsec_YOUR_WEBHOOK_SECRET_HERE
STRIPE_IDENTITY_ENABLED=true

# =============================================================================
# SENDGRID CONFIGURATION
# =============================================================================
SENDGRID_API_KEY={sendgrid_key}
FROM_EMAIL={from_email}

# =============================================================================
# APPLICATION CONFIGURATION
# =============================================================================
SECRET_KEY={secret_key}
ENVIRONMENT={environment}

# =============================================================================
# PLATFORM SETTINGS
# =============================================================================
PLATFORM_FEE_PERCENTAGE=15
RATE_LIMIT_PER_MINUTE=100
ADMIN_RATE_LIMIT_PER_MINUTE=1000
"""
    
    # Write to file
    with open(env_path, 'w') as f:
        f.write(env_content)
    
    print()
    print("=" * 70)
    print("✅ .env file created successfully!")
    print("=" * 70)
    print()
    print("📋 Next Steps:")
    print("1. Download Firebase service account key from Firebase Console")
    print("2. Save it to: ./firebase/service-account-key.json")
    print("3. Run: python backend/main.py")
    print()
    print("⚠️  SECURITY REMINDER:")
    print("- Never commit .env to Git (already in .gitignore)")
    print("- Never share your SECRET keys publicly")
    print("- Use test keys (sk_test_...) for development")
    print()

if __name__ == "__main__":
    create_env_file()
