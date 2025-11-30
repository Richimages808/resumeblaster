"""
Authentication utilities and decorators for JWT verification.
"""

from functools import wraps
from typing import Callable, Optional
from flask import request, g
import logging

from backend.core.firebase_admin import firebase_admin_instance
from backend.core.exceptions import AuthenticationError, AuthorizationError

logger = logging.getLogger(__name__)


def get_auth_token() -> Optional[str]:
    """
    Extract the authentication token from the request header.
    
    Returns:
        Optional[str]: The token if present, None otherwise.
    """
    auth_header = request.headers.get('Authorization', '')
    
    if auth_header.startswith('Bearer '):
        return auth_header.replace('Bearer ', '', 1)
    
    return None


def verify_token(token: str) -> dict:
    """
    Verify a Firebase ID token and return the decoded claims.
    
    Args:
        token: The Firebase ID token to verify.
    
    Returns:
        dict: Decoded token containing user information.
    
    Raises:
        AuthenticationError: If token verification fails.
    """
    try:
        decoded_token = firebase_admin_instance.verify_id_token(token)
        return decoded_token
    except Exception as e:
        logger.warning(f"Token verification failed: {str(e)}")
        raise AuthenticationError(f"Invalid or expired token: {str(e)}")


def require_auth(f: Callable) -> Callable:
    """
    Decorator to require authentication for a route.
    Verifies the Firebase ID token and adds user info to Flask's g object.
    
    Usage:
        @app.route('/protected')
        @require_auth
        def protected_route():
            user_id = g.user_id
            return {'message': 'Success'}
    
    Raises:
        AuthenticationError: If no token is provided or token is invalid.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_auth_token()
        
        if not token:
            raise AuthenticationError("No authentication token provided")
        
        try:
            decoded_token = verify_token(token)
            
            # Store user information in Flask's g object
            g.user_id = decoded_token['uid']
            g.user_email = decoded_token.get('email')
            g.user_role = decoded_token.get('role', 'user')
            g.user_claims = decoded_token
            
            logger.debug(f"Authenticated user: {g.user_id} with role: {g.user_role}")
            
        except AuthenticationError:
            raise
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            raise AuthenticationError(f"Authentication failed: {str(e)}")
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_role(*allowed_roles: str) -> Callable:
    """
    Decorator to require specific roles for a route.
    Must be used in combination with @require_auth.
    
    Args:
        *allowed_roles: Variable number of allowed role names.
    
    Usage:
        @app.route('/admin')
        @require_auth
        @require_role('admin', 'super_admin')
        def admin_route():
            return {'message': 'Admin access granted'}
    
    Raises:
        AuthorizationError: If user doesn't have required role.
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_role = getattr(g, 'user_role', None)
            
            if not user_role:
                raise AuthenticationError("User role not found. Ensure @require_auth is applied first.")
            
            if user_role not in allowed_roles:
                logger.warning(
                    f"Authorization failed: User {g.user_id} with role '{user_role}' "
                    f"attempted to access route requiring roles: {allowed_roles}"
                )
                raise AuthorizationError(
                    f"Access denied. Required roles: {', '.join(allowed_roles)}"
                )
            
            logger.debug(f"Authorization granted for user {g.user_id} with role {user_role}")
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def require_admin(f: Callable) -> Callable:
    """
    Decorator to require admin or super_admin role.
    Convenience wrapper around @require_role.
    
    Usage:
        @app.route('/admin/users')
        @require_auth
        @require_admin
        def list_users():
            return {'users': [...]}
    """
    return require_role('admin', 'super_admin')(f)


def require_talent(f: Callable) -> Callable:
    """
    Decorator to require talent role.
    
    Usage:
        @app.route('/talent/portfolio')
        @require_auth
        @require_talent
        def update_portfolio():
            return {'message': 'Portfolio updated'}
    """
    return require_role('talent')(f)


def require_client(f: Callable) -> Callable:
    """
    Decorator to require client role.
    
    Usage:
        @app.route('/bookings/create')
        @require_auth
        @require_client
        def create_booking():
            return {'message': 'Booking created'}
    """
    return require_role('client')(f)


def get_current_user_id() -> str:
    """
    Get the current authenticated user's ID from Flask's g object.
    
    Returns:
        str: The user ID.
    
    Raises:
        AuthenticationError: If no user is authenticated.
    """
    user_id = getattr(g, 'user_id', None)
    
    if not user_id:
        raise AuthenticationError("No authenticated user found")
    
    return user_id


def get_current_user_role() -> str:
    """
    Get the current authenticated user's role from Flask's g object.
    
    Returns:
        str: The user role.
    
    Raises:
        AuthenticationError: If no user is authenticated.
    """
    user_role = getattr(g, 'user_role', None)
    
    if not user_role:
        raise AuthenticationError("No authenticated user found")
    
    return user_role
