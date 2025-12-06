import firebase_admin
from firebase_admin import credentials, firestore
import os

if not firebase_admin._apps:
    cred_path = 'd:/Antigravity Repository/firebase/service-account-key.json'
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

db = firestore.client()
import firebase_admin
from firebase_admin import credentials, firestore
import os

if not firebase_admin._apps:
    cred_path = 'd:/Antigravity Repository/firebase/service-account-key.json'
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

db = firestore.client()

# Query for test users
users = db.collection('users').where('is_test_data', '==', True).limit(20).stream()

print("Checking test users for portfolio data...")
for user in users:
    user_doc_data = user.to_dict()
    email = user_doc_data.get('email')
    print(f"User: {user.id} / Email: {email}")
    profile_ref = db.collection('users').document(user.id).collection('talentProfile').document('profile')
    profile = profile_ref.get()
    
    if profile.exists:
        data = profile.to_dict()
        name = data.get('name', 'N/A')
        print(f"  Name: {name}")
        portfolio = data.get('portfolio')
        if portfolio:
            print(f"  Portfolio found! Count: {len(portfolio)}")
            print(f"  First Image: {portfolio[0]}")
        else:
            print("  NO PORTFOLIO FOUND in profile data.")
            print(f"  Keys: {list(data.keys())}")
    else:
        print("  No profile document found.")
