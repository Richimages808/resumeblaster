"""
Authentication API routes.
Handles user signup, login, and token management.
"""

from flask import Blueprint, request, jsonify, g
from pydantic import ValidationError as PydanticValidationError

from backend.core.firebase_admin import firebase_admin_instance
from backend.core.auth import require_auth
from backend.core.exceptions import ValidationError, ConflictError
from backend.models.user import UserCreate
from backend.services.user_service import UserService

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')


@auth_bp.route('/signup', methods=['POST'])
async def signup():
    """
    Create a new user account.
    
    Request Body:
        {
            "email": "user@example.com",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe",
            "phone": "+1234567890"
        }
    
    Returns:
        201: User created successfully
        400: Validation error
        409: User already exists
    """
    try:
        data = request.get_json()
        
        # Validate input
        user_data = UserCreate(**data)
        
        # Create user in Firebase Auth
        user_record = firebase_admin_instance.auth.create_user(
            email=user_data.email,
            password=user_data.password,
            display_name=f"{user_data.first_name} {user_data.last_name}"
        )
        
        # Create user in Firestore
        user_dict = await UserService.create_user(user_data, user_record.uid)
        
        return jsonify({
            'message': 'User created successfully',
            'user': user_dict
        }), 201
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ConflictError as e:
        return jsonify({'error': e.message}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/me', methods=['GET'])
@require_auth
def get_current_user():
    """
    Get current authenticated user.
    
    Returns:
        200: User data
        401: Unauthorized
    """
    try:
        user_id = g.user_id
        user_data = UserService.get_user(user_id)
        
        return jsonify({'user': user_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
