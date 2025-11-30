"""
Admin middleware for verifying admin access.
Provides additional security checks for admin-only routes.
"""

from functools import wraps
from typing import Callable
from flask import g
import logging

from backend.core.exceptions import AuthorizationError
from backend.core.permissions import UserRole, Permissions

logger = logging.getLogger(__name__)


def require_admin_access(f: Callable) -> Callable:
    """
    Decorator to require admin or super_admin access.
    Must be used after @require_auth decorator.
    
    Usage:
        @app.route('/admin/users')
        @require_auth
        @require_admin_access
        def list_all_users():
            return {'users': [...]}
    
    Raises:
        AuthorizationError: If user is not an admin.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_role = getattr(g, 'user_role', None)
        user_id = getattr(g, 'user_id', None)
        
        if not user_role or not user_id:
            raise AuthorizationError("Authentication required for admin access")
        
        # Check if user has admin role
        if not Permissions.has_role(user_role, UserRole.ADMIN):
            logger.warning(
                f"Unauthorized admin access attempt by user {user_id} "
                f"with role '{user_role}'"
            )
            raise AuthorizationError(
                "Admin access required. This incident will be logged."
            )
        
        logger.info(f"Admin access granted to user {user_id} with role '{user_role}'")
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_super_admin_access(f: Callable) -> Callable:
    """
    Decorator to require super_admin access only.
    For the most sensitive operations.
    
    Usage:
        @app.route('/admin/system/reset')
        @require_auth
        @require_super_admin_access
        def reset_system():
            return {'message': 'System reset'}
    
    Raises:
        AuthorizationError: If user is not a super admin.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_role = getattr(g, 'user_role', None)
        user_id = getattr(g, 'user_id', None)
        
        if not user_role or not user_id:
            raise AuthorizationError("Authentication required for super admin access")
        
        # Check if user has super_admin role (exact match, no hierarchy)
        if user_role != UserRole.SUPER_ADMIN.value:
            logger.warning(
                f"Unauthorized super admin access attempt by user {user_id} "
                f"with role '{user_role}'"
            )
            raise AuthorizationError(
                "Super admin access required. This incident will be logged."
            )
        
        logger.info(f"Super admin access granted to user {user_id}")
        
        return f(*args, **kwargs)
    
    return decorated_function


def log_admin_action(action: str, details: dict = None) -> None:
    """
    Log admin actions for audit trail.
    
    Args:
        action: Description of the admin action.
        details: Additional details about the action.
    """
    user_id = getattr(g, 'user_id', 'unknown')
    user_role = getattr(g, 'user_role', 'unknown')
    
    log_message = f"ADMIN ACTION: {action} by user {user_id} (role: {user_role})"
    
    if details:
        log_message += f" - Details: {details}"
    
    logger.info(log_message)
    
    # TODO: Store in audit log collection in Firestore
    # This would be implemented in a future iteration
