"""
Firebase Admin SDK initialization and service instances.
Provides singleton instances for Firestore, Storage, and Auth.
"""

import firebase_admin
from firebase_admin import credentials, auth, firestore, storage
from typing import Optional
import logging
import os

from backend.config import config

logger = logging.getLogger(__name__)


class FirebaseAdmin:
    """
    Singleton class for Firebase Admin SDK initialization.
    Provides access to Firestore, Storage, and Auth services.
    """
    
    _instance: Optional['FirebaseAdmin'] = None
    _initialized: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Firebase Admin SDK if not already initialized."""
        if not self._initialized:
            self._initialize_firebase()
            self._initialized = True
    
    def _initialize_firebase(self) -> None:
        """
        Initialize Firebase Admin SDK with service account credentials.
        
        Raises:
            ValueError: If Firebase configuration is invalid.
        """
        try:
            # Initialize Firebase Admin SDK
            # Use service account if explicitly configured and file exists
            if (config.FIREBASE_SERVICE_ACCOUNT_PATH and 
                os.path.exists(config.FIREBASE_SERVICE_ACCOUNT_PATH)):
                # Load service account credentials for development
                cred = credentials.Certificate(config.FIREBASE_SERVICE_ACCOUNT_PATH)
                firebase_admin.initialize_app(cred, {
                    'storageBucket': config.FIREBASE_STORAGE_BUCKET,
                    'projectId': config.FIREBASE_PROJECT_ID
                })
            else:
                # Use Application Default Credentials (ADC) for production or if file missing
                firebase_admin.initialize_app(options={
                    'storageBucket': config.FIREBASE_STORAGE_BUCKET,
                    'projectId': config.FIREBASE_PROJECT_ID
                })
            
            logger.info(
                f"Firebase Admin SDK initialized successfully for project: "
                f"{config.FIREBASE_PROJECT_ID}"
            )
            
        except Exception as e:
            logger.error(f"Failed to initialize Firebase Admin SDK: {str(e)}")
            raise ValueError(f"Firebase initialization failed: {str(e)}")
    
    @property
    def db(self) -> firestore.Client:
        """
        Get Firestore database client.
        
        Returns:
            firestore.Client: Firestore database client instance.
        """
        return firestore.client()
    
    @property
    def bucket(self):
        """
        Get Firebase Storage bucket.
        
        Returns:
            storage.Bucket: Firebase Storage bucket instance.
        """
        return storage.bucket()
    
    @property
    def auth(self):
        """
        Get Firebase Auth module.
        
        Returns:
            Firebase Auth module for user management.
        """
        return auth
    
    def verify_id_token(self, id_token: str, check_revoked: bool = True) -> dict:
        """
        Verify a Firebase ID token (JWT).
        
        Args:
            id_token: The Firebase ID token to verify.
            check_revoked: Whether to check if the token has been revoked.
        
        Returns:
            dict: Decoded token containing user information.
        
        Raises:
            auth.InvalidIdTokenError: If the token is invalid.
            auth.ExpiredIdTokenError: If the token has expired.
            auth.RevokedIdTokenError: If the token has been revoked.
        """
        try:
            decoded_token = auth.verify_id_token(id_token, check_revoked=check_revoked)
            return decoded_token
        except Exception as e:
            logger.warning(f"Token verification failed: {str(e)}")
            raise
    
    def set_custom_user_claims(self, uid: str, claims: dict) -> None:
        """
        Set custom claims on a user's ID token.
        
        Args:
            uid: The user ID.
            claims: Dictionary of custom claims to set (e.g., {'role': 'admin'}).
        
        Raises:
            auth.UserNotFoundError: If the user doesn't exist.
        """
        try:
            auth.set_custom_user_claims(uid, claims)
            logger.info(f"Custom claims set for user {uid}: {claims}")
        except Exception as e:
            logger.error(f"Failed to set custom claims for user {uid}: {str(e)}")
            raise
    
    def get_user(self, uid: str):
        """
        Get user information by UID.
        
        Args:
            uid: The user ID.
        
        Returns:
            UserRecord: Firebase user record.
        
        Raises:
            auth.UserNotFoundError: If the user doesn't exist.
        """
        try:
            return auth.get_user(uid)
        except Exception as e:
            logger.error(f"Failed to get user {uid}: {str(e)}")
            raise
    
    def delete_user(self, uid: str) -> None:
        """
        Delete a user from Firebase Auth.
        
        Args:
            uid: The user ID to delete.
        
        Raises:
            auth.UserNotFoundError: If the user doesn't exist.
        """
        try:
            auth.delete_user(uid)
            logger.info(f"User {uid} deleted successfully")
        except Exception as e:
            logger.error(f"Failed to delete user {uid}: {str(e)}")
            raise


# Create singleton instance
firebase_admin_instance = FirebaseAdmin()

# Export convenient aliases
db = firebase_admin_instance.db
bucket = firebase_admin_instance.bucket
auth_client = firebase_admin_instance.auth
