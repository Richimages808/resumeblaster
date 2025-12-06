import firebase_admin
from firebase_admin import credentials, auth, firestore
import random

if not firebase_admin._apps:
    cred_path = 'd:/Antigravity Repository/firebase/service-account-key.json'
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

db = firestore.client()

def create_verified_talent():
    email = "verified.talent@example.com"
    password = "password123"
    name = "Verified Talent"
    
    try:
        user = auth.get_user_by_email(email)
        print(f"User {email} already exists. Deleting...")
        auth.delete_user(user.uid)
    except:
        pass

    user = auth.create_user(
        email=email,
        password=password,
        display_name=name
    )
    print(f"Created user: {user.uid}")

    auth.set_custom_user_claims(user.uid, {'role': 'client'})

    # Create user document
    db.collection('users').document(user.uid).set({
        'email': email,
        'role': 'client',
        'is_test_data': True,
        'created_at': firestore.SERVER_TIMESTAMP
    })

    # Create talent profile
    portfolio_images = [
        "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?auto=format&fit=crop&w=800&q=80"
    ]

    profile_data = {
        'name': name,
        'bio': "I am a verified talent for testing purposes.",
        'category': "Model",
        'location': "New York, NY",
        'rate': 150,
        'rating': 5.0,
        'reviews': 10,
        'profile_image_url': portfolio_images[0],
        'portfolio': portfolio_images,
        'stats': {
            'height': "5'9\"",
            'measurements': "34-24-35"
        },
        'traits': ["Verified", "Test"]
    }

    db.collection('users').document(user.uid).collection('talentProfile').document('profile').set(profile_data)
    print(f"Created talent profile for {name} with {len(portfolio_images)} images.")

if __name__ == "__main__":
    create_verified_talent()
