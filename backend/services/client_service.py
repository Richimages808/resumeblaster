"""
Client service for managing client profiles and verification.
Handles client verification via Stripe Identity and Business Verification.
"""

from typing import Optional, Dict, Any
from datetime import datetime
import logging
import stripe

from backend.core.firebase_admin import db
from backend.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    ExternalServiceError,
    ConflictError
)
from backend.models.user import ClientProfileCreate, ClientType
from backend.config import config

logger = logging.getLogger(__name__)

# Initialize Stripe
stripe.api_key = config.STRIPE_SECRET_KEY


class ClientService:
    """Service for client management and verification."""
    
    USERS_COLLECTION = 'users'
    
    @staticmethod
    async def create_client_profile(uid: str, profile_data: ClientProfileCreate) -> Dict[str, Any]:
        """
        Create client profile.
        
        Args:
            uid: User's Firebase UID.
            profile_data: Client profile data.
        
        Returns:
            dict: Created client profile.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
            ConflictError: If client profile already exists.
        """
        try:
            user_ref = db.collection(ClientService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            # Check if client profile already exists
            client_profile_ref = user_ref.collection('clientProfile').document('profile')
            if client_profile_ref.get().exists:
                raise ConflictError("Client profile already exists")
            
            # Create client profile
            client_profile_dict = {
                'client_type': profile_data.client_type.value,
                'company_name': profile_data.company_name,
                'ein': profile_data.ein,
                'verified': False,
                'verification_date': None,
                'verification_method': None,
                'stripe_verification_session_id': None,
                'background_check_status': 'pending',
                'stats': {
                    'total_bookings': 0,
                    'total_spent': 0,
                    'rating': 0.0
                },
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            client_profile_ref.set(client_profile_dict)
            
            logger.info(f"Client profile created for user {uid}")
            
            return client_profile_dict
            
        except (ResourceNotFoundError, ConflictError):
            raise
        except Exception as e:
            logger.error(f"Failed to create client profile for {uid}: {str(e)}")
            raise
    
    @staticmethod
    async def initiate_verification(uid: str) -> Dict[str, Any]:
        """
        Initiate client verification via Stripe Identity or Business Verification.
        
        Args:
            uid: User's Firebase UID.
        
        Returns:
            dict: Verification session data with client_secret for frontend.
        
        Raises:
            ResourceNotFoundError: If client profile doesn't exist.
            ExternalServiceError: If Stripe API fails.
        """
        try:
            user_ref = db.collection(ClientService.USERS_COLLECTION).document(uid)
            client_profile_ref = user_ref.collection('clientProfile').document('profile')
            client_doc = client_profile_ref.get()
            
            if not client_doc.exists:
                raise ResourceNotFoundError("Client profile", uid)
            
            client_data = client_doc.to_dict()
            client_type = client_data.get('client_type')
            
            if not config.STRIPE_IDENTITY_ENABLED:
                logger.warning("Stripe Identity not enabled, skipping verification")
                return {
                    'verification_method': 'manual',
                    'message': 'Manual verification required'
                }
            
            # Create Stripe verification session based on client type
            if client_type == ClientType.INDIVIDUAL.value:
                # Use Stripe Identity for individual verification
                verification_session = stripe.identity.VerificationSession.create(
                    type='document',
                    metadata={'user_id': uid}
                )
                
                verification_method = 'stripe_identity'
                
            else:  # Business client
                # Use Stripe Business Verification
                # Note: This is a simplified example - actual implementation
                # would use Stripe's business verification API
                verification_session = stripe.identity.VerificationSession.create(
                    type='document',
                    metadata={
                        'user_id': uid,
                        'company_name': client_data.get('company_name'),
                        'ein': client_data.get('ein')
                    }
                )
                
                verification_method = 'stripe_business'
            
            # Update client profile with session ID
            client_profile_ref.update({
                'stripe_verification_session_id': verification_session.id,
                'verification_method': verification_method,
                'background_check_status': 'in_progress',
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Verification initiated for client {uid} via {verification_method}")
            
            return {
                'session_id': verification_session.id,
                'client_secret': verification_session.client_secret,
                'verification_method': verification_method,
                'url': verification_session.url
            }
            
        except ResourceNotFoundError:
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Stripe verification failed for {uid}: {str(e)}")
            raise ExternalServiceError("Stripe", str(e))
        except Exception as e:
            logger.error(f"Failed to initiate verification for {uid}: {str(e)}")
            raise
    
    @staticmethod
    async def check_verification_status(uid: str) -> Dict[str, Any]:
        """
        Check verification status from Stripe.
        
        Args:
            uid: User's Firebase UID.
        
        Returns:
            dict: Verification status.
        
        Raises:
            ResourceNotFoundError: If client profile doesn't exist.
        """
        try:
            user_ref = db.collection(ClientService.USERS_COLLECTION).document(uid)
            client_profile_ref = user_ref.collection('clientProfile').document('profile')
            client_doc = client_profile_ref.get()
            
            if not client_doc.exists:
                raise ResourceNotFoundError("Client profile", uid)
            
            client_data = client_doc.to_dict()
            session_id = client_data.get('stripe_verification_session_id')
            
            if not session_id:
                return {
                    'status': client_data.get('background_check_status'),
                    'verified': client_data.get('verified', False)
                }
            
            # Retrieve verification session from Stripe
            verification_session = stripe.identity.VerificationSession.retrieve(session_id)
            
            status = verification_session.status
            verified = status == 'verified'
            
            # Update client profile if verification completed
            if verified and not client_data.get('verified'):
                client_profile_ref.update({
                    'verified': True,
                    'verification_date': datetime.utcnow(),
                    'background_check_status': 'approved',
                    'updated_at': datetime.utcnow()
                })
                
                # Update user role to client
                from backend.core.permissions import UserRole, set_user_role
                user_ref.update({'role': UserRole.CLIENT.value})
                await set_user_role(uid, UserRole.CLIENT)
                
                logger.info(f"Client {uid} verified successfully")
            
            elif status == 'requires_input':
                client_profile_ref.update({
                    'background_check_status': 'manual_review',
                    'updated_at': datetime.utcnow()
                })
            
            return {
                'status': status,
                'verified': verified,
                'last_error': verification_session.last_error
            }
            
        except ResourceNotFoundError:
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Failed to check verification status for {uid}: {str(e)}")
            raise ExternalServiceError("Stripe", str(e))
        except Exception as e:
            logger.error(f"Failed to check verification status for {uid}: {str(e)}")
            raise
    
    @staticmethod
    def get_client_profile(uid: str) -> Dict[str, Any]:
        """
        Get client profile.
        
        Args:
            uid: User's Firebase UID.
        
        Returns:
            dict: Client profile data.
        
        Raises:
            ResourceNotFoundError: If client profile doesn't exist.
        """
        try:
            client_profile_ref = (
                db.collection(ClientService.USERS_COLLECTION)
                .document(uid)
                .collection('clientProfile')
                .document('profile')
            )
            
            client_doc = client_profile_ref.get()
            
            if not client_doc.exists:
                raise ResourceNotFoundError("Client profile", uid)
            
            return client_doc.to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get client profile for {uid}: {str(e)}")
            raise
    
    @staticmethod
    async def manual_approve_client(uid: str, admin_notes: Optional[str] = None) -> Dict[str, Any]:
        """
        Manually approve a client (admin action).
        
        Args:
            uid: User's Firebase UID.
            admin_notes: Optional notes from admin.
        
        Returns:
            dict: Updated client profile.
        
        Raises:
            ResourceNotFoundError: If client profile doesn't exist.
        """
        try:
            user_ref = db.collection(ClientService.USERS_COLLECTION).document(uid)
            client_profile_ref = user_ref.collection('clientProfile').document('profile')
            client_doc = client_profile_ref.get()
            
            if not client_doc.exists:
                raise ResourceNotFoundError("Client profile", uid)
            
            # Update client profile
            client_profile_ref.update({
                'verified': True,
                'verification_date': datetime.utcnow(),
                'verification_method': 'manual',
                'background_check_status': 'approved',
                'admin_notes': admin_notes,
                'updated_at': datetime.utcnow()
            })
            
            # Update user role to client
            from backend.core.permissions import UserRole, set_user_role
            user_ref.update({'role': UserRole.CLIENT.value})
            await set_user_role(uid, UserRole.CLIENT)
            
            logger.info(f"Client {uid} manually approved by admin")
            
            return client_profile_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to manually approve client {uid}: {str(e)}")
            raise
