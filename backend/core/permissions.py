"""
Role-Based Access Control (RBAC) utilities.
Defines user roles and permission checking logic.
"""

from enum import Enum
from typing import List, Optional, Union
import logging

from backend.core.firebase_admin import firebase_admin_instance
from backend.core.exceptions import AuthorizationError

logger = logging.getLogger(__name__)


class UserRole(str, Enum):
    """Enumeration of user roles in the system."""
    
    USER = "user"  # Default role for new signups
    TALENT = "talent"  # Approved talent (models, photographers, etc.)
    CLIENT = "client"  # Verified clients who can book talent
    ADMIN = "admin"  # Platform administrators
    SUPER_ADMIN = "super_admin"  # Super administrators with full access


class UserStatus(str, Enum):
    """Enumeration of user account statuses."""
    
    PENDING = "pending"  # Awaiting approval (for talent)
    APPROVED = "approved"  # Account approved and active
    SUSPENDED = "suspended"  # Account temporarily suspended
    REJECTED = "rejected"  # Application rejected (for talent)


class Permissions:
    """
    Permission management for role-based access control.
    Defines what actions each role can perform.
    """
    
    # Role hierarchy (higher roles inherit permissions from lower roles)
    ROLE_HIERARCHY = {
        UserRole.SUPER_ADMIN: [UserRole.ADMIN, UserRole.CLIENT, UserRole.TALENT, UserRole.USER],
        UserRole.ADMIN: [UserRole.CLIENT, UserRole.TALENT, UserRole.USER],
        UserRole.CLIENT: [UserRole.USER],
        UserRole.TALENT: [UserRole.USER],
        UserRole.USER: []
    }
    
    @classmethod
    def has_role(cls, user_role: str, required_role: str) -> bool:
        """
        Check if a user's role satisfies the required role.
        Takes into account role hierarchy.
        
        Args:
            user_role: The user's current role.
            required_role: The role required for the action.
        
        Returns:
            bool: True if user has the required role or higher.
        """
        try:
            user_role_enum = UserRole(user_role)
            required_role_enum = UserRole(required_role)
        except ValueError:
            return False
        
        # Direct match
        if user_role_enum == required_role_enum:
            return True
        
        # Check hierarchy
        inherited_roles = cls.ROLE_HIERARCHY.get(user_role_enum, [])
        return required_role_enum in inherited_roles
    
    @classmethod
    def can_access_user_data(cls, requesting_user_id: str, target_user_id: str, requesting_user_role: str) -> bool:
        """
        Check if a user can access another user's data.
        
        Args:
            requesting_user_id: ID of the user making the request.
            target_user_id: ID of the user whose data is being accessed.
            requesting_user_role: Role of the requesting user.
        
        Returns:
            bool: True if access is allowed.
        """
        # Users can always access their own data
        if requesting_user_id == target_user_id:
            return True
        
        # Admins can access any user's data
        if cls.has_role(requesting_user_role, UserRole.ADMIN):
            return True
        
        return False
    
    @classmethod
    def can_approve_talent(cls, user_role: str) -> bool:
        """Check if user can approve talent applications."""
        return cls.has_role(user_role, UserRole.ADMIN)
    
    @classmethod
    def can_suspend_user(cls, user_role: str) -> bool:
        """Check if user can suspend other users."""
        return cls.has_role(user_role, UserRole.ADMIN)
    
    @classmethod
    def can_resolve_dispute(cls, user_role: str) -> bool:
        """Check if user can resolve disputes."""
        return cls.has_role(user_role, UserRole.ADMIN)
    
    @classmethod
    def can_create_booking(cls, user_role: str) -> bool:
        """Check if user can create bookings."""
        return cls.has_role(user_role, UserRole.CLIENT)
    
    @classmethod
    def can_accept_booking(cls, user_role: str) -> bool:
        """Check if user can accept bookings."""
        return cls.has_role(user_role, UserRole.TALENT)
    
    @classmethod
    def can_view_analytics(cls, user_role: str) -> bool:
        """Check if user can view system-wide analytics."""
        return cls.has_role(user_role, UserRole.ADMIN)


def set_user_role(uid: str, role: Union[UserRole, str]) -> None:
    """
    Set a user's role by updating their custom claims in Firebase Auth.
    
    Args:
        uid: The user's Firebase UID.
        role: The role to assign (UserRole enum or string).
    
    Raises:
        Exception: If setting custom claims fails.
    """
    try:
        if isinstance(role, str):
            # Try to convert string to UserRole, handling case sensitivity
            try:
                role = UserRole(role.lower())
            except ValueError:
                # Fallback or error? Let's default to USER if invalid?
                # Or just use the string value if it doesn't match?
                # Better to error if invalid role.
                logger.warning(f"Invalid role string '{role}', defaulting to USER")
                role = UserRole.USER

        firebase_admin_instance.set_custom_user_claims(uid, {'role': role.value})
        logger.info(f"Role '{role.value}' assigned to user {uid}")
    except Exception as e:
        logger.error(f"Failed to set role for user {uid}: {str(e)}")
        raise


def get_user_role(uid: str) -> Optional[UserRole]:
    """
    Get a user's role from their Firebase Auth custom claims.
    
    Args:
        uid: The user's Firebase UID.
    
    Returns:
        Optional[UserRole]: The user's role, or None if not set.
    """
    try:
        user = firebase_admin_instance.get_user(uid)
        custom_claims = user.custom_claims or {}
        role_value = custom_claims.get('role', UserRole.USER.value)
        return UserRole(role_value)
    except Exception as e:
        logger.error(f"Failed to get role for user {uid}: {str(e)}")
        return None


def check_permission(user_role: str, required_permission: str) -> None:
    """
    Check if a user has a specific permission.
    
    Args:
        user_role: The user's role.
        required_permission: The required permission.
    
    Raises:
        AuthorizationError: If user doesn't have the required permission.
    """
    permission_checks = {
        'approve_talent': Permissions.can_approve_talent,
        'suspend_user': Permissions.can_suspend_user,
        'resolve_dispute': Permissions.can_resolve_dispute,
        'create_booking': Permissions.can_create_booking,
        'accept_booking': Permissions.can_accept_booking,
        'view_analytics': Permissions.can_view_analytics,
    }
    
    check_function = permission_checks.get(required_permission)
    
    if not check_function:
        raise ValueError(f"Unknown permission: {required_permission}")
    
    if not check_function(user_role):
        raise AuthorizationError(
            f"User with role '{user_role}' does not have permission: {required_permission}"
        )
