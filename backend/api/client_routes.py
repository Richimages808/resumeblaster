"""
Client API routes.
"""

from flask import Blueprint, request, jsonify, g
from pydantic import ValidationError as PydanticValidationError

from backend.core.auth import require_auth
from backend.core.exceptions import ResourceNotFoundError, ConflictError
from backend.models.user import ClientProfileCreate
from backend.services.client_service import ClientService

clients_bp = Blueprint('clients', __name__, url_prefix='/api/v1/clients')


@clients_bp.route('/profile', methods=['POST'])
@require_auth
async def create_client_profile():
    """Create client profile."""
    try:
        data = request.get_json()
        profile_data = ClientProfileCreate(**data)
        
        profile = await ClientService.create_client_profile(g.user_id, profile_data)
        
        return jsonify({
            'message': 'Client profile created',
            'profile': profile
        }), 201
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ConflictError as e:
        return jsonify({'error': e.message}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/profile', methods=['GET'])
@require_auth
def get_client_profile():
    """Get client profile."""
    try:
        profile = ClientService.get_client_profile(g.user_id)
        return jsonify({'profile': profile}), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/verification/initiate', methods=['POST'])
@require_auth
async def initiate_verification():
    """Initiate Stripe verification."""
    try:
        verification_data = await ClientService.initiate_verification(g.user_id)
        return jsonify(verification_data), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@clients_bp.route('/verification/status', methods=['GET'])
@require_auth
async def check_verification_status():
    """Check verification status."""
    try:
        status = await ClientService.check_verification_status(g.user_id)
        return jsonify(status), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
