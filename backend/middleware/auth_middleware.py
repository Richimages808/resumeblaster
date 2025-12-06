"""
Authentication middleware for Flask application.
Handles JWT token verification for all protected routes.
"""

from flask import Flask, request, jsonify
import logging

from backend.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    TalentBookingException
)
from backend.core.firebase_admin import firebase_admin_instance
from functools import wraps

logger = logging.getLogger(__name__)


def require_auth(f):
    """
    Decorator to require authentication for a route.
    Verifies Firebase ID token from Authorization header.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Missing Authorization header'}), 401
        
        try:
            token = auth_header.split("Bearer ")[1]
            # Verify token
            decoded_token = firebase_admin_instance.auth.verify_id_token(token)
            request.user = decoded_token
        except Exception as e:
            logger.warning(f"Token verification failed: {e}")
            return jsonify({'error': 'Invalid token'}), 401
            
        return f(*args, **kwargs)
    return decorated_function


def register_auth_middleware(app: Flask) -> None:
    """
    Register authentication middleware with the Flask application.
    
    Args:
        app: Flask application instance.
    """
    
    @app.before_request
    def log_request():
        """Log incoming requests for debugging."""
        logger.debug(
            f"{request.method} {request.path} - "
            f"IP: {request.remote_addr} - "
            f"User-Agent: {request.headers.get('User-Agent', 'Unknown')}"
        )
        print(f"DEBUG: Request: {request.method} {request.path}")
    
    @app.after_request
    def add_security_headers(response):
        """Add security headers to all responses."""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response
    
    @app.errorhandler(AuthenticationError)
    def handle_authentication_error(error: AuthenticationError):
        """Handle authentication errors."""
        logger.warning(f"Authentication error: {error.message}")
        print(f"DEBUG: Handling AuthenticationError: {error.message}", flush=True)
        return jsonify({
            'error': 'Authentication failed',
            'message': error.message
        }), error.status_code
    
    @app.errorhandler(AuthorizationError)
    def handle_authorization_error(error: AuthorizationError):
        """Handle authorization errors."""
        logger.warning(f"Authorization error: {error.message}")
        return jsonify({
            'error': 'Access denied',
            'message': error.message
        }), error.status_code
    
    @app.errorhandler(TalentBookingException)
    def handle_talent_booking_error(error: TalentBookingException):
        """Handle all custom application errors."""
        logger.error(f"Application error: {error.message}")
        return jsonify({
            'error': error.__class__.__name__,
            'message': error.message
        }), error.status_code
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404 errors."""
        return jsonify({
            'error': 'Not found',
            'message': 'The requested resource was not found'
        }), 404
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle 500 errors."""
        logger.error(f"Internal server error: {str(error)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred'
        }), 500
    
    logger.info("Authentication middleware registered successfully")
