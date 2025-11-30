import sys
import os
import asyncio
import logging
import random
from datetime import datetime, timedelta, date

# Add root directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure we use the local service account
os.environ['APP_FIREBASE_SERVICE_ACCOUNT_PATH'] = 'firebase/service-account-key.json'
os.environ['ENVIRONMENT'] = 'development'

try:
    from firebase_admin import firestore, auth
    from backend.core.firebase_admin import db, auth_client
    from backend.models.user import UserRole, UserStatus
    from backend.models.booking import BookingStatus
    from backend.models.dispute import DisputeReason, DisputeStatus
except Exception as e:
    logger.error(f"Failed to import backend modules: {e}")
    sys.exit(1)

# Mock Data Generators
def generate_phone():
    return f"+1{random.randint(2000000000, 9999999999)}"

async def seed_data():
    logger.info("Starting bulk data seeding...")
    
    # 1. Fetch existing users to link data
    clients = []
    talent = []
    
    docs = db.collection('users').stream()
    for doc in docs:
        data = doc.to_dict()
        uid = doc.id
        if data.get('role') == UserRole.CLIENT:
            clients.append(uid)
        elif data.get('role') == UserRole.TALENT:
            talent.append(uid)
            
    if not clients or not talent:
        logger.error("No clients or talent found. Please run seed_users.py first.")
        return

    # 2. Generate 20 Signup Requests (Pending Users)
    logger.info("Generating 20 Signup Requests...")
    for i in range(20):
        email = f"pending_user_{i+1}@test.com"
        try:
            # Check if exists
            try:
                auth_client.get_user_by_email(email)
                logger.info(f"User {email} already exists, skipping.")
                continue
            except:
                pass

            user_record = auth_client.create_user(
                email=email,
                password="Password123!",
                display_name=f"Pending User {i+1}",
                email_verified=False
            )
            
            # Randomly assign role
            role = random.choice([UserRole.TALENT, UserRole.CLIENT])
            auth_client.set_custom_user_claims(user_record.uid, {'role': role})
            
            user_doc = {
                'email': email,
                'first_name': "Pending",
                'last_name': f"User {i+1}",
                'role': role,
                'status': UserStatus.PENDING,
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            }
            db.collection('users').document(user_record.uid).set(user_doc)
            
            # Create pending profile
            if role == UserRole.TALENT:
                profile_doc = {
                    'bio': "I am waiting for approval.",
                    'categories': ['model'],
                    'location': {'city': 'Los Angeles', 'state': 'CA'},
                    'rates': {'hourly': 50, 'daily': 400, 'negotiable': True},
                    'availability': [],
                    'stats': {'total_shoots': 0, 'total_earnings': 0, 'rating': 0}
                }
                db.collection('talent_profiles').document(user_record.uid).set(profile_doc)
            else:
                 profile_doc = {
                    'client_type': 'individual',
                    'verified': False,
                    'background_check_status': 'pending',
                    'stats': {'total_bookings': 0, 'total_spent': 0, 'rating': 0}
                }
                 db.collection('client_profiles').document(user_record.uid).set(profile_doc)

        except Exception as e:
            logger.error(f"Failed to create pending user {email}: {e}")

    # 3. Generate 20 Completed Jobs
    logger.info("Generating 20 Completed Jobs...")
    completed_job_ids = []
    for i in range(20):
        client_id = random.choice(clients)
        talent_id = random.choice(talent)
        
        booking_ref = db.collection('bookings').document()
        booking_id = booking_ref.id
        completed_job_ids.append(booking_id)
        
        total = random.randint(500, 5000)
        fee = total * 0.15
        payout = total - fee
        
        booking_doc = {
            'booking_id': booking_id,
            'client_id': client_id,
            'talent_ids': [talent_id],
            'status': BookingStatus.COMPLETED,
            'shoot_date': datetime.now().strftime("%Y-%m-%d"), # String for simplicity in mock
            'location': {
                'address': '123 Studio Lane',
                'city': 'New York',
                'state': 'NY'
            },
            'budget': {
                'total': total,
                'upfront_percentage': 25,
                'escrow_amount': 0,
                'remaining_amount': 0,
                'platform_fee': fee,
                'talent_payout': payout
            },
            'payment_terms': 30,
            'description': f"Mock Completed Job {i+1}",
            'created_at': firestore.SERVER_TIMESTAMP,
            'updated_at': firestore.SERVER_TIMESTAMP
        }
        booking_ref.set(booking_doc)

    # 4. Generate 10 In-Progress Jobs
    logger.info("Generating 10 In-Progress Jobs...")
    for i in range(10):
        client_id = random.choice(clients)
        talent_id = random.choice(talent)
        
        booking_ref = db.collection('bookings').document()
        booking_id = booking_ref.id
        
        total = random.randint(800, 3000)
        fee = total * 0.15
        payout = total - fee
        
        booking_doc = {
            'booking_id': booking_id,
            'client_id': client_id,
            'talent_ids': [talent_id],
            'status': BookingStatus.IN_PROGRESS,
            'shoot_date': (datetime.now() + timedelta(days=random.randint(1, 10))).strftime("%Y-%m-%d"),
            'location': {
                'address': '456 On Location Blvd',
                'city': 'Los Angeles',
                'state': 'CA'
            },
            'budget': {
                'total': total,
                'upfront_percentage': 50,
                'escrow_amount': total * 0.5,
                'remaining_amount': total * 0.5,
                'platform_fee': fee,
                'talent_payout': payout
            },
            'payment_terms': 30,
            'description': f"Mock In-Progress Job {i+1}",
            'created_at': firestore.SERVER_TIMESTAMP,
            'updated_at': firestore.SERVER_TIMESTAMP
        }
        booking_ref.set(booking_doc)

    # 5. Generate 20 Disputes
    logger.info("Generating 20 Disputes...")
    for i in range(20):
        # Use completed jobs for disputes or generate new ones if needed
        # For simplicity, we'll create disputes for some of the completed jobs we just made
        # or create new dummy booking references if we run out.
        
        booking_id = completed_job_ids[i] if i < len(completed_job_ids) else f"legacy_booking_{i}"
        
        dispute_ref = db.collection('disputes').document()
        
        reason = random.choice(list(DisputeReason))
        status = random.choice(list(DisputeStatus))
        
        dispute_doc = {
            'booking_id': booking_id,
            'initiator_id': random.choice(clients + talent), # Random initiator
            'respondent_id': random.choice(clients + talent), # Random respondent
            'reason': reason,
            'status': status,
            'description': f"This is a mock dispute description for {reason}.",
            'evidence_urls': [],
            'created_at': firestore.SERVER_TIMESTAMP,
            'updated_at': firestore.SERVER_TIMESTAMP
        }
        dispute_ref.set(dispute_doc)

    logger.info("Bulk data seeding complete!")

if __name__ == "__main__":
    asyncio.run(seed_data())
