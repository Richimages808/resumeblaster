"""
Talent API routes.
"""

from flask import Blueprint, request, jsonify, g
from pydantic import ValidationError as PydanticValidationError

from backend.core.auth import require_auth, require_talent
from backend.core.exceptions import ResourceNotFoundError, ConflictError
from backend.models.user import TalentApplicationRequest, TalentProfileUpdate
from backend.services.talent_service import TalentService

talent_bp = Blueprint('talent', __name__, url_prefix='/api/v1/talent')


@talent_bp.route('/apply', methods=['POST'])
@require_auth
async def apply_as_talent():
    """Submit talent application."""
    try:
        data = request.get_json()
        application = TalentApplicationRequest(**data)
        
        talent_profile = await TalentService.apply_as_talent(g.user_id, application)
        
        return jsonify({
            'message': 'Application submitted successfully',
            'talent_profile': talent_profile
        }), 201
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ConflictError as e:
        return jsonify({'error': e.message}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@talent_bp.route('/profile', methods=['GET'])
@require_auth
@require_talent
def get_talent_profile():
    """Get talent profile."""
    try:
        profile = TalentService.get_talent_profile(g.user_id)
        return jsonify({'profile': profile}), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@talent_bp.route('/profile', methods=['PATCH'])
@require_auth
@require_talent
def update_talent_profile():
    """Update talent profile."""
    try:
        data = request.get_json()
        update_data = TalentProfileUpdate(**data)
        
        profile = TalentService.update_talent_profile(g.user_id, update_data)
        return jsonify({'profile': profile}), 200
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@talent_bp.route('/portfolio/<portfolio_id>', methods=['GET'])
def get_portfolio(portfolio_id: str):
    """Get portfolio (public endpoint)."""
    try:
        portfolio = TalentService.get_portfolio(portfolio_id)
        return jsonify({'portfolio': portfolio}), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@talent_bp.route('/portfolio/<portfolio_id>/items', methods=['POST'])
@require_auth
@require_talent
async def add_portfolio_item(portfolio_id: str):
    """Add item to portfolio."""
    try:
        data = request.get_json()
        item = await TalentService.add_portfolio_item(portfolio_id, data)
        
        return jsonify({'item': item}), 201
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
