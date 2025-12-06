import firebase_admin
from firebase_admin import credentials, firestore, auth
import os
import random
import uuid
from datetime import datetime

# Initialize Firebase Admin
if not firebase_admin._apps:
    cred_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
    if not cred_path:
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

db = firestore.client()

# Data Pools
FIRST_NAMES = ["Emma", "Liam", "Olivia", "Noah", "Ava", "Oliver", "Isabella", "Elijah", "Sophia", "Lucas", "Mia", "Mason", "Charlotte", "Logan", "Amelia", "Alexander", "Harper", "Ethan", "Evelyn", "Jacob", "Abigail", "Michael", "Emily", "Daniel", "Elizabeth", "Henry", "Mila", "Jackson", "Ella", "Sebastian"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"]
CITIES = ["New York, NY", "Los Angeles, CA", "Chicago, IL", "Miami, FL", "Austin, TX", "London, UK", "Paris, FR", "Toronto, CA", "Berlin, DE", "Tokyo, JP"]

# Expanded Image Pool (using reliable Unsplash IDs)
IMAGES = [
    "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1529626455594-4ff0802cfb7e?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1521119989659-a83eee488058?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1531123897727-8f129e1688ce?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1513956589380-bad6acb9b9d4?auto=format&fit=crop&w=800&q=80",
    "https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?auto=format&fit=crop&w=800&q=80"
]

def create_talent(role, category, traits, index, specific_type):
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    email = f"{first_name.lower()}.{last_name.lower()}.{index}@example.com"
    password = "password123"
    
    # Create Auth User
    try:
        user = auth.get_user_by_email(email)
        uid = user.uid
        print(f"User {email} already exists. Using UID: {uid}")
    except auth.UserNotFoundError:
        user = auth.create_user(
            email=email,
            password=password,
            email_verified=True,
            display_name=f"{first_name} {last_name}"
        )
        uid = user.uid
        print(f"Created Auth User: {email} ({uid})")

    # Set Custom Claims
    try:
        auth.set_custom_user_claims(uid, {'role': 'talent'})
    except Exception as e:
        print(f"Error setting claims for {uid}: {e}")

    city_full = random.choice(CITIES)
    city, state = city_full.split(', ')
    
    # Ensure traits include the specific type
    final_traits = traits.copy()
    if specific_type in ['Petite', 'Mature', 'Editorial']:
        if specific_type not in final_traits:
            final_traits.append(specific_type)
            
    possible_traits = ["Professional", "Reliable", "Creative", "Energetic", "Versatile", "Experienced"]
    final_traits.extend(random.sample(possible_traits, 2))
    
    # Generate 10 Portfolio Images
    portfolio_images = random.choices(IMAGES, k=10)
    
    # User Doc
    user_data = {
        'uid': uid,
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'role': 'talent',
        'status': 'approved',
        'profile_image_url': portfolio_images[0], # Use first image as profile
        'created_at': datetime.now(),
        'is_test_data': True
    }
    
    # Talent Profile Doc
    profile_data = {
        'bio': f"Experienced {category} specializing in {', '.join(final_traits)}. Based in {city}.",
        'categories': [category],
        'traits': final_traits,
        'location': {
            'city': city,
            'state': state,
            'country': 'USA' if len(state) == 2 else 'UK'
        },
        'rates': {
            'daily': random.randint(500, 5000),
            'hourly': random.randint(100, 500)
        },
        'stats': {
            'rating': round(random.uniform(4.5, 5.0), 1),
            'review_count': random.randint(5, 100)
        },
        'availability': [],
        'portfolio_id': str(uuid.uuid4()),
        'portfolio': portfolio_images # Add explicit portfolio array
    }
    
    # Write to Firestore
    batch = db.batch()
    user_ref = db.collection('users').document(uid)
    profile_ref = user_ref.collection('talentProfile').document('profile')
    
    batch.set(user_ref, user_data)
    batch.set(profile_ref, profile_data)
    batch.commit()
    
    return f"{email} / {password}"

def seed_data():
    print("Starting data seeding...")
    accounts = []
    
    # 1. Models
    print("\nGenerating Models...")
    for i in range(10):
        acc = create_talent('talent', 'Model', ['Fashion', 'Commercial'], i, 'Model')
        accounts.append(f"Model: {acc}")
        
    # 2. Photographers
    print("\nGenerating Photographers...")
    for i in range(10):
        acc = create_talent('talent', 'Photographer', ['Portrait', 'Studio'], i, 'Photographer')
        accounts.append(f"Photographer: {acc}")
        
    # 3. Stylists
    print("\nGenerating Stylists...")
    for i in range(10):
        acc = create_talent('talent', 'Stylist', ['Wardrobe', 'Prop'], i, 'Stylist')
        accounts.append(f"Stylist: {acc}")
        
    # 4. Petite Models
    print("\nGenerating Petite Models...")
    for i in range(10):
        acc = create_talent('talent', 'Model', ['Petite', 'Commercial'], i, 'Petite')
        accounts.append(f"Petite: {acc}")
        
    # 5. Mature Models
    print("\nGenerating Mature Models...")
    for i in range(10):
        acc = create_talent('talent', 'Model', ['Mature', 'Lifestyle'], i, 'Mature')
        accounts.append(f"Mature: {acc}")
        
    # 6. Editorial Models
    print("\nGenerating Editorial Models...")
    for i in range(10):
        acc = create_talent('talent', 'Model', ['Editorial', 'High Fashion'], i, 'Editorial')
        accounts.append(f"Editorial: {acc}")
        
    print("\nSeeding complete!")
    print("\n--- Created Accounts ---")
    for acc in accounts:
        print(acc)

if __name__ == "__main__":
    seed_data()
