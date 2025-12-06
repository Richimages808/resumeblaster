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
from backend.services.email_service import email_service
from backend.core.firebase_admin import db
import uuid
import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')


@auth_bp.route('/signup', methods=['POST'])
def signup():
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
        user_dict = UserService.create_user(user_data, user_record.uid)
        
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


@auth_bp.route('/signup/client', methods=['POST'])
def signup_client():
    """
    Create a new client account.
    
    Request Body:
        {
            "email": "client@example.com",
            "password": "SecurePass123",
            "first_name": "Jane",
            "last_name": "Doe",
            "phone": "+1234567890",
            "client_type": "business",  # or "individual"
            "company_name": "Acme Corp", # optional if individual
            "ein": "12-3456789" # optional
        }
    """
    try:
        data = request.get_json()
        
        # 1. Create User (Auth + Firestore)
        user_data = UserCreate(**data)
        
        # Create user in Firebase Auth
        user_record = firebase_admin_instance.auth.create_user(
            email=user_data.email,
            password=user_data.password,
            display_name=f"{user_data.first_name} {user_data.last_name}"
        )
        
        # Create user in Firestore with CLIENT role
        from backend.core.permissions import UserRole
        user_dict = UserService.create_user(user_data, user_record.uid, role=UserRole.CLIENT)
        
        # 2. Create Client Profile
        from backend.models.user import ClientProfileCreate, ClientType
        from backend.services.client_service import ClientService
        
        client_profile_data = ClientProfileCreate(
            client_type=data.get('client_type', ClientType.INDIVIDUAL.value),
            company_name=data.get('company_name'),
            ein=data.get('ein')
        )
        
        client_profile = ClientService.create_client_profile(user_record.uid, client_profile_data)
        
        return jsonify({
            'message': 'Client account created successfully',
            'user': user_dict,
            'profile': client_profile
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


@auth_bp.route('/request-account', methods=['POST'])
def request_account():
    """
    Submit an account request.
    
    Request Body:
        {
            "email": "user@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "role": "Model",
            "portfolio": {...}
        }
    """
    try:
        data = request.get_json()
        email = data.get('email')
        
        # Check if email already exists in Auth or Requests
        try:
            firebase_admin_instance.auth.get_user_by_email(email)
            return jsonify({'error': 'Account with this email already exists'}), 409
        except:
            pass # User does not exist, proceed

        # Generate verification token
        token = str(uuid.uuid4())
        
        request_data = {
            **data,
            "status": "pending",
            "verification_token": token,
            "email_verified": False,
            "created_at": datetime.datetime.utcnow(),
            "updated_at": datetime.datetime.utcnow()
        }
        
        # Store in Firestore
        db.collection('account_requests').add(request_data)
        
        # Send verification email
        email_service.send_verification_email(email, token)
        
        response_data = {'message': 'Account request submitted. Please check your email to verify.'}
        
        # In development, return the token for easier testing
        from backend.config import config
        if config.is_development():
            response_data['debug_token'] = token
            response_data['debug_message'] = 'DEVELOPMENT MODE: Use this token to verify email if SMTP is not configured.'
        
        return jsonify(response_data), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/verify-email', methods=['GET'])
def verify_email():
    """
    Verify email using token.
    """
    try:
        token = request.args.get('token')
        if not token:
            return jsonify({'error': 'Token is required'}), 400
            
        # Find request with this token
        docs = db.collection('account_requests').where('verification_token', '==', token).limit(1).stream()
        request_doc = next(docs, None)
        
        if not request_doc:
            return jsonify({'error': 'Invalid or expired token'}), 400
            
        # Update status
        doc_ref = db.collection('account_requests').document(request_doc.id)
        doc_ref.update({
            'email_verified': True,
            'status': 'verified', # Ready for admin review
            'updated_at': datetime.datetime.utcnow()
        })
        
        return jsonify({'message': 'Email verified successfully. Your application is now under review.'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
