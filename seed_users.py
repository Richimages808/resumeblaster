import sys
import os
import asyncio
import logging

# Add root directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure we use the local service account
os.environ['APP_FIREBASE_SERVICE_ACCOUNT_PATH'] = 'firebase/service-account-key.json'
os.environ['ENVIRONMENT'] = 'development'

try:
    from firebase_admin import firestore
    from backend.core.firebase_admin import db, auth_client
    from backend.models.user import UserRole, UserStatus
except Exception as e:
    logger.error(f"Failed to import backend modules: {e}")
    sys.exit(1)

async def seed_users():
    users = [
        # Admin
        {
            "email": "Richimages808@gmail.com",
            "password": "Password123!",
            "first_name": "Rich",
            "last_name": "Admin",
            "role": UserRole.SUPER_ADMIN,
            "category": None
        },
        # Clients
        {
            "email": "client1@test.com",
            "password": "Password123!",
            "first_name": "Client",
            "last_name": "One",
            "role": UserRole.CLIENT,
            "category": None
        },
        {
            "email": "client2@test.com",
            "password": "Password123!",
            "first_name": "Client",
            "last_name": "Two",
            "role": UserRole.CLIENT,
            "category": None
        },
        {
            "email": "client3@test.com",
            "password": "Password123!",
            "first_name": "Client",
            "last_name": "Three",
            "role": UserRole.CLIENT,
            "category": None
        },
        # Models
        {
            "email": "model1@test.com",
            "password": "Password123!",
            "first_name": "Model",
            "last_name": "One",
            "role": UserRole.TALENT,
            "category": "model"
        },
        {
            "email": "model2@test.com",
            "password": "Password123!",
            "first_name": "Model",
            "last_name": "Two",
            "role": UserRole.TALENT,
            "category": "model"
        },
        {
            "email": "model3@test.com",
            "password": "Password123!",
            "first_name": "Model",
            "last_name": "Three",
            "role": UserRole.TALENT,
            "category": "model"
        },
        # Photographers
        {
            "email": "photo1@test.com",
            "password": "Password123!",
            "first_name": "Photo",
            "last_name": "One",
            "role": UserRole.TALENT,
            "category": "photographer"
        },
        {
            "email": "photo2@test.com",
            "password": "Password123!",
            "first_name": "Photo",
            "last_name": "Two",
            "role": UserRole.TALENT,
            "category": "photographer"
        },
        # Makeup Artist
        {
            "email": "mua1@test.com",
            "password": "Password123!",
            "first_name": "Makeup",
            "last_name": "Artist",
            "role": UserRole.TALENT,
            "category": "makeup_artist"
        },
        # Stylist
        {
            "email": "stylist1@test.com",
            "password": "Password123!",
            "first_name": "Stylist",
            "last_name": "One",
            "role": UserRole.TALENT,
            "category": "wardrobe_stylist"
        }
    ]

    print("\n| Role | Name | Email | Password |")
    print("|---|---|---|---|")

    for user_data in users:
        try:
            # 1. Create or Get User in Auth
            try:
                user_record = auth_client.get_user_by_email(user_data['email'])
                # Update password if exists
                auth_client.update_user(user_record.uid, password=user_data['password'])
                logger.info(f"Updated existing user: {user_data['email']}")
            except Exception:
                user_record = auth_client.create_user(
                    email=user_data['email'],
                    password=user_data['password'],
                    display_name=f"{user_data['first_name']} {user_data['last_name']}",
                    email_verified=True
                )
                logger.info(f"Created new user: {user_data['email']}")

            # 2. Set Custom Claims (Role)
            auth_client.set_custom_user_claims(user_record.uid, {'role': user_data['role']})

            # 3. Create Firestore User Document
            user_doc = {
                'email': user_data['email'],
                'first_name': user_data['first_name'],
                'last_name': user_data['last_name'],
                'role': user_data['role'],
                'status': UserStatus.APPROVED,
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            }
            db.collection('users').document(user_record.uid).set(user_doc, merge=True)

            # 4. Create Profile Document based on Role
            if user_data['role'] == UserRole.TALENT:
                profile_doc = {
                    'bio': f"I am a professional {user_data['category']}.",
                    'categories': [user_data['category']],
                    'location': {'city': 'New York', 'state': 'NY'},
                    'rates': {'hourly': 100, 'daily': 800, 'negotiable': True},
                    'availability': [],
                    'stats': {'total_shoots': 0, 'total_earnings': 0, 'rating': 5.0}
                }
                db.collection('talent_profiles').document(user_record.uid).set(profile_doc, merge=True)
            
            elif user_data['role'] == UserRole.CLIENT:
                profile_doc = {
                    'client_type': 'business',
                    'company_name': f"{user_data['last_name']} Productions",
                    'verified': True,
                    'background_check_status': 'cleared',
                    'stats': {'total_bookings': 0, 'total_spent': 0, 'rating': 5.0}
                }
                db.collection('client_profiles').document(user_record.uid).set(profile_doc, merge=True)

            print(f"| {user_data['role']} | {user_data['first_name']} {user_data['last_name']} | {user_data['email']} | {user_data['password']} |")

        except Exception as e:
            logger.error(f"Failed to process user {user_data['email']}: {e}")

if __name__ == "__main__":
    asyncio.run(seed_users())
