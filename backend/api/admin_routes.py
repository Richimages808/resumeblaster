"""
Admin API routes.
"""

from flask import Blueprint, request, jsonify, g
from pydantic import ValidationError as PydanticValidationError

from backend.core.auth import require_auth, require_admin
from backend.core.exceptions import ResourceNotFoundError
from backend.models.user import UserApprovalRequest
from backend.models.dispute import DisputeResolution
from backend.services.user_service import UserService
from backend.services.client_service import ClientService
from backend.services.dispute_service import DisputeService
from backend.services.analytics_service import AnalyticsService

admin_bp = Blueprint('admin', __name__, url_prefix='/api/v1/admin')


@admin_bp.route('/users/<user_id>/approve', methods=['POST'])
@require_auth
@require_admin
async def approve_user(user_id: str):
    """Approve or reject user (talent application)."""
    try:
        data = request.get_json()
        approval_data = UserApprovalRequest(**data)
        
        user = await UserService.approve_user(user_id, approval_data)
        
        return jsonify({
            'message': 'User status updated',
            'user': user
        }), 200
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<user_id>/suspend', methods=['POST'])
@require_auth
@require_admin
def suspend_user(user_id: str):
    """Suspend user account."""
    try:
        data = request.get_json()
        reason = data.get('reason')
        
        user = UserService.suspend_user(user_id, reason)
        
        return jsonify({
            'message': 'User suspended',
            'user': user
        }), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/clients/<user_id>/approve', methods=['POST'])
@require_auth
@require_admin
async def manually_approve_client(user_id: str):
    """Manually approve client (fallback for failed verification)."""
    try:
        data = request.get_json()
        notes = data.get('notes')
        
        profile = await ClientService.manual_approve_client(user_id, notes)
        
        return jsonify({
            'message': 'Client manually approved',
            'profile': profile
        }), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/disputes', methods=['GET'])
@require_auth
@require_admin
def list_disputes():
    """List all disputes."""
    try:
        status = request.args.get('status')
        limit = request.args.get('limit', 20, type=int)
        
        disputes = DisputeService.list_disputes(status, limit)
        
        return jsonify({'disputes': disputes}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/disputes/<dispute_id>/resolve', methods=['POST'])
@require_auth
@require_admin
async def resolve_dispute(dispute_id: str):
    """Resolve a dispute."""
    try:
        data = request.get_json()
        resolution_data = DisputeResolution(**data)
        
        dispute = await DisputeService.resolve_dispute(dispute_id, g.user_id, resolution_data)
        
        return jsonify({
            'message': 'Dispute resolved',
            'dispute': dispute
        }), 200
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/analytics', methods=['GET'])
@require_auth
@require_admin
def get_admin_analytics():
    """Get system-wide analytics."""
    try:
        analytics = AnalyticsService.get_admin_analytics()
        return jsonify({'analytics': analytics}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
