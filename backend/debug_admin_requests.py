
import firebase_admin
from firebase_admin import credentials, firestore
import os
import sys

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from backend.config import config

def debug_requests():
    # Initialize Firebase if not already initialized
    if not firebase_admin._apps:
        cred = credentials.Certificate(os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'))
        firebase_admin.initialize_app(cred)

    print(f"Project ID: {firebase_admin.get_app().project_id}")
    db = firestore.client()
    
    print("Listing documents in 'account_requests' collection:")
    docs = db.collection('account_requests').stream()
    
    count = 0
    for doc in docs:
        count += 1
        print(f"ID: {doc.id}, Data: {doc.to_dict().get('email', 'No Email')}")
        
    print(f"Total documents found: {count}")

if __name__ == "__main__":
    debug_requests()
