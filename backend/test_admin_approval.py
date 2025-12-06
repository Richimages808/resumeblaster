
import requests
import firebase_admin
from firebase_admin import credentials, auth, firestore
import os
import sys
import json

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from backend.config import config

def test_approval():
    # Initialize Firebase
    if not firebase_admin._apps:
        cred = credentials.Certificate(os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'))
        firebase_admin.initialize_app(cred)

    db = firestore.client()
    
    # 1. Get a pending request
    print("Fetching a pending request...")
    requests_ref = db.collection('account_requests').where('status', '==', 'pending').limit(1)
    docs = list(requests_ref.stream())
    
    if not docs:
        print("No pending requests found.")
        return

    req_id = docs[0].id
    req_data = docs[0].to_dict()
    print(f"Found request: {req_id} ({req_data.get('email')})")

    # 2. Login as admin
    print("Logging in as admin...")
    api_key = "AIzaSyBUYpy3L0nNrM81ZQmJNeoglyjTSjwIPg4"
    auth_url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
    
    try:
        resp = requests.post(auth_url, json={
            "email": "admin@example.com",
            "password": "password123",
            "returnSecureToken": True
        })
        resp.raise_for_status()
        id_token = resp.json()['idToken']
        print("Logged in successfully.")
    except Exception as e:
        print(f"Login failed: {e}")
        if hasattr(e, 'response') and e.response:
            print(e.response.text)
        return

    # Delete Auth user if exists (cleanup)
    email = req_data.get('email')
    try:
        user = auth.get_user_by_email(email)
        print(f"User {email} exists ({user.uid}), deleting...")
        auth.delete_user(user.uid)
        print("User deleted.")
    except auth.UserNotFoundError:
        print(f"User {email} does not exist (clean).")
    except Exception as e:
        print(f"Error checking/deleting user: {e}")

    # Update request to be verified and have names
    print(f"Updating request {req_id} to email_verified=True and adding names...")
    db.collection('account_requests').document(req_id).update({
        'email_verified': True,
        'first_name': 'Test',
        'last_name': 'User'
    })

    # 3. Call Approve Endpoint
    print(f"Approving request {req_id}...")
    base_url = os.getenv('API_URL', 'http://localhost:5001/api/v1')
    url = f"{base_url}/admin/requests/{req_id}/approve"
    headers = {
        "Authorization": f"Bearer {id_token}",
        "Content-Type": "application/json"
    }
    
    try:
        resp = requests.post(url, headers=headers)
        print(f"Response Code: {resp.status_code}")
        print(f"Response Body: {resp.text}")
    except Exception as e:
        print(f"Request failed: {e}")


if __name__ == "__main__":
    test_approval()
