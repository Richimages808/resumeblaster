"""
User service for managing user accounts.
Handles CRUD operations and user profile management.
"""

from typing import Optional, Dict, Any
from datetime import datetime
import logging

from backend.core.firebase_admin import db, firebase_admin_instance
from backend.core.permissions import UserRole, UserStatus, set_user_role
from backend.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    ConflictError,
    AuthorizationError
)
from backend.models.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserApprovalRequest
)

logger = logging.getLogger(__name__)


class UserService:
    """Service for user management operations."""
    
    USERS_COLLECTION = 'users'
    
    @staticmethod
    def create_user(user_data: UserCreate, firebase_uid: str, role: UserRole = UserRole.USER) -> Dict[str, Any]:
        """
        Create a new user in Firestore after Firebase Auth signup.
        
        Args:
            user_data: User creation data.
            firebase_uid: Firebase Auth UID.
            role: User role (default: USER).
        
        Returns:
            dict: Created user data.
        
        Raises:
            ConflictError: If user already exists.
        """
        try:
            # Check if user already exists
            user_ref = db.collection(UserService.USERS_COLLECTION).document(firebase_uid)
            user_doc = user_ref.get()
            
            if user_doc.exists:
                raise ConflictError(f"User with UID {firebase_uid} already exists")
            
            # Create user document
            user_dict = {
                'uid': firebase_uid,
                'email': user_data.email,
                'first_name': user_data.first_name,
                'last_name': user_data.last_name,
                'phone': user_data.phone,
                'role': role.value,
                'status': UserStatus.APPROVED.value,  # Regular users auto-approved
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow(),
                'profile_image_url': None
            }
            
            user_ref.set(user_dict)
            
            # Set default role in Firebase Auth custom claims
            set_user_role(firebase_uid, role)
            
            logger.info(f"User created successfully: {firebase_uid}")
            
            return user_dict
            
        except ConflictError:
            raise
        except Exception as e:
            logger.error(f"Failed to create user {firebase_uid}: {str(e)}")
            raise
    
    @staticmethod
    def get_user(uid: str) -> Dict[str, Any]:
        """
        Get user by UID.
        
        Args:
            uid: User's Firebase UID.
        
        Returns:
            dict: User data.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
        """
        try:
            user_ref = db.collection(UserService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            return user_doc.to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get user {uid}: {str(e)}")
            raise
    
    @staticmethod
    def update_user(uid: str, user_data: UserUpdate) -> Dict[str, Any]:
        """
        Update user information.
        
        Args:
            uid: User's Firebase UID.
            user_data: Updated user data.
        
        Returns:
            dict: Updated user data.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
        """
        try:
            user_ref = db.collection(UserService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            # Build update dict (only include non-None values)
            update_dict = {
                k: v for k, v in user_data.dict().items() 
                if v is not None
            }
            update_dict['updated_at'] = datetime.utcnow()
            
            user_ref.update(update_dict)
            
            logger.info(f"User updated successfully: {uid}")
            
            # Return updated user
            return user_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to update user {uid}: {str(e)}")
            raise
    
    @staticmethod
    def delete_user(uid: str) -> None:
        """
        Delete user from Firestore and Firebase Auth.
        
        Args:
            uid: User's Firebase UID.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
        """
        try:
            # Delete from Firestore
            user_ref = db.collection(UserService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            user_ref.delete()
            
            # Delete from Firebase Auth
            firebase_admin_instance.delete_user(uid)
            
            logger.info(f"User deleted successfully: {uid}")
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to delete user {uid}: {str(e)}")
            raise
    
    @staticmethod
    def list_users(
        role: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List users with optional filters.
        
        Args:
            role: Filter by role.
            status: Filter by status.
            limit: Maximum number of users to return.
            offset: Number of users to skip.
        
        Returns:
            dict: {users: [...], total: int, limit: int, offset: int}
        """
        try:
            query = db.collection(UserService.USERS_COLLECTION)
            
            # Apply filters
            if role:
                query = query.where('role', '==', role)
            if status:
                query = query.where('status', '==', status)
            
            # Get total count (for pagination)
            all_docs = query.stream()
            total = sum(1 for _ in all_docs)
            
            # Apply pagination
            query = query.limit(limit).offset(offset)
            
            users = [doc.to_dict() for doc in query.stream()]
            
            return {
                'users': users,
                'total': total,
                'limit': limit,
                'offset': offset
            }
            
        except Exception as e:
            logger.error(f"Failed to list users: {str(e)}")
            raise
    
    @staticmethod
    def approve_user(uid: str, approval_data: UserApprovalRequest) -> Dict[str, Any]:
        """
        Approve or reject a user (typically for talent applications).
        
        Args:
            uid: User's Firebase UID.
            approval_data: Approval/rejection data.
        
        Returns:
            dict: Updated user data.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
        """
        try:
            user_ref = db.collection(UserService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            user_data = user_doc.to_dict()
            
            # Update status
            update_dict = {
                'status': approval_data.status.value,
                'updated_at': datetime.utcnow()
            }
            
            # If approved and user applied for talent role, update role
            if approval_data.status == UserStatus.APPROVED:
                if user_data.get('role') == UserRole.USER.value:
                    # Check if they have a talent profile
                    talent_profile_ref = user_ref.collection('talentProfile').limit(1)
                    if talent_profile_ref.get():
                        update_dict['role'] = UserRole.TALENT.value
                        set_user_role(uid, UserRole.TALENT)
            
            user_ref.update(update_dict)
            
            logger.info(
                f"User {uid} {'approved' if approval_data.status == UserStatus.APPROVED else 'rejected'}"
            )
            
            return user_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to approve user {uid}: {str(e)}")
            raise
    
    @staticmethod
    def suspend_user(uid: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """
        Suspend a user account.
        
        Args:
            uid: User's Firebase UID.
            reason: Reason for suspension.
        
        Returns:
            dict: Updated user data.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
        """
        try:
            user_ref = db.collection(UserService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            update_dict = {
                'status': UserStatus.SUSPENDED.value,
                'suspension_reason': reason,
                'suspended_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            user_ref.update(update_dict)
            
            logger.info(f"User suspended: {uid} - Reason: {reason}")
            
            return user_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to suspend user {uid}: {str(e)}")
            raise
    
    @staticmethod
    def reactivate_user(uid: str) -> Dict[str, Any]:
        """
        Reactivate a suspended user account.
        
        Args:
            uid: User's Firebase UID.
        
        Returns:
            dict: Updated user data.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
        """
        try:
            user_ref = db.collection(UserService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            update_dict = {
                'status': UserStatus.APPROVED.value,
                'suspension_reason': None,
                'suspended_at': None,
                'updated_at': datetime.utcnow()
            }
            
            user_ref.update(update_dict)
            
            logger.info(f"User reactivated: {uid}")
            
            return user_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to reactivate user {uid}: {str(e)}")
            raise
