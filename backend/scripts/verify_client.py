
import firebase_admin
from firebase_admin import credentials, firestore, auth
from backend.config import config

# Initialize Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(config.FIREBASE_SERVICE_ACCOUNT_PATH)
    firebase_admin.initialize_app(cred, {
        'projectId': config.FIREBASE_PROJECT_ID,
        'storageBucket': config.FIREBASE_STORAGE_BUCKET
    })

db = firestore.client()

def verify_client(email):
    try:
        user = auth.get_user_by_email(email)
        uid = user.uid
        print(f"Found user {email} with UID {uid}")
        
        # Update user doc
        user_ref = db.collection('users').document(uid)
        user_ref.update({'role': 'client'}) # Ensure role is client
        
        # Update client profile
        client_ref = user_ref.collection('clientProfile').document('profile')
        if not client_ref.get().exists:
             client_ref.set({'verified': True})
        else:
            client_ref.update({'verified': True})
            
        print(f"Verified client {email}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_client("client_final_test@example.com")
