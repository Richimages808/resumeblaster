import firebase_admin
from firebase_admin import auth, credentials
import os

# Initialize Firebase Admin if not already initialized
if not firebase_admin._apps:
    # Try env var first, then default path
    cred_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
    if not cred_path:
        # Default path relative to backend or root
        possible_paths = [
            "./firebase/service-account-key.json",
            "../firebase/service-account-key.json",
            "d:/Antigravity Repository/firebase/service-account-key.json"
        ]
        for path in possible_paths:
            if os.path.exists(path):
                cred_path = path
                break
    
    if not cred_path:
        raise FileNotFoundError("Could not find Firebase service account key.")
        
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

def create_admin_user():
    email = "admin@example.com"
    password = "password123"
    
    try:
        user = auth.get_user_by_email(email)
        print(f"User {email} already exists. UID: {user.uid}")
        # Update password to ensure it matches
        auth.update_user(user.uid, password=password)
        print(f"Password for {email} reset to: {password}")
        
    except auth.UserNotFoundError:
        user = auth.create_user(
            email=email,
            password=password,
            email_verified=True
        )
        print(f"Created new user: {email}")
        print(f"UID: {user.uid}")

    # Set custom claims for admin role
    auth.set_custom_user_claims(user.uid, {'role': 'admin'})
    print(f"Set role 'admin' for user {email}")

if __name__ == "__main__":
    create_admin_user()
