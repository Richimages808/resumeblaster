"""
User management API routes.
"""

from flask import Blueprint, request, jsonify, g
from pydantic import ValidationError as PydanticValidationError

from backend.core.auth import require_auth, require_admin
from backend.core.exceptions import ResourceNotFoundError
from backend.models.user import UserUpdate
from backend.services.user_service import UserService
from backend.services.analytics_service import AnalyticsService

users_bp = Blueprint('users', __name__, url_prefix='/api/v1/users')


@users_bp.route('/<user_id>', methods=['GET'])
@require_auth
def get_user(user_id: str):
    """Get user by ID."""
    try:
        # Users can only view their own profile unless admin
        if user_id != g.user_id and g.user_role not in ['admin', 'super_admin']:
            return jsonify({'error': 'Unauthorized'}), 403
        
        user_data = UserService.get_user(user_id)
        return jsonify({'user': user_data}), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>', methods=['PATCH'])
@require_auth
def update_user(user_id: str):
    """Update user profile."""
    try:
        # Users can only update their own profile
        if user_id != g.user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        update_data = UserUpdate(**data)
        
        user_data = UserService.update_user(user_id, update_data)
        return jsonify({'user': user_data}), 200
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>/analytics', methods=['GET'])
@require_auth
def get_user_analytics(user_id: str):
    """Get analytics for user."""
    try:
        # Users can only view their own analytics
        if user_id != g.user_id and g.user_role not in ['admin', 'super_admin']:
            return jsonify({'error': 'Unauthorized'}), 403
        
        user_data = UserService.get_user(user_id)
        role = user_data.get('role')
        
        if role == 'talent':
            analytics = AnalyticsService.get_talent_analytics(user_id)
        elif role == 'client':
            analytics = AnalyticsService.get_client_analytics(user_id)
        else:
            return jsonify({'error': 'Analytics not available for this user type'}), 400
        
        return jsonify({'analytics': analytics}), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('', methods=['GET'])
@require_auth
@require_admin
def list_users():
    """List all users (admin only)."""
    try:
        role = request.args.get('role')
        status = request.args.get('status')
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        
        result = UserService.list_users(role, status, limit, offset)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
