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
from backend.core.firebase_admin import db, firebase_admin_instance
from backend.services.email_service import email_service
from backend.models.user import UserCreate
from backend.core.permissions import set_user_role
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/api/v1/admin')


@admin_bp.route('/users/<user_id>/approve', methods=['POST'])
@require_auth
@require_admin
def approve_user(user_id: str):
    """Approve or reject user (talent application)."""
    try:
        data = request.get_json()
        approval_data = UserApprovalRequest(**data)
        
        user = UserService.approve_user(user_id, approval_data)
        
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
def manually_approve_client(user_id: str):
    """Manually approve client (fallback for failed verification)."""
    try:
        data = request.get_json()
        notes = data.get('notes')
        
        profile = ClientService.manual_approve_client(user_id, notes)
        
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
def resolve_dispute(dispute_id: str):
    """Resolve a dispute."""
    try:
        data = request.get_json()
        resolution_data = DisputeResolution(**data)
        
        dispute = DisputeService.resolve_dispute(dispute_id, g.user_id, resolution_data)
        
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


@admin_bp.route('/requests/<request_id>/approve', methods=['POST'])
@require_auth
@require_admin
def approve_account_request(request_id: str):
    """
    Approve an account request.
    Creates the Auth user and sends welcome email.
    """
    try:
        # Get request
        req_ref = db.collection('account_requests').document(request_id)
        req_doc = req_ref.get()
        
        if not req_doc.exists:
            return jsonify({'error': 'Request not found'}), 404
            
        req_data = req_doc.to_dict()
        
        if req_data.get('status') == 'approved':
            return jsonify({'error': 'Request already approved'}), 400
            
        if not req_data.get('email_verified'):
            return jsonify({'error': 'Email not verified'}), 400

        # Create Auth User
        try:
            user_record = firebase_admin_instance.auth.create_user(
                email=req_data['email'],
                email_verified=True,
                display_name=f"{req_data.get('first_name', '')} {req_data.get('last_name', '')}".strip(),
                disabled=False
            )
        except Exception as e:
            # If user already exists, maybe just link? For now, error.
            return jsonify({'error': f"Failed to create Auth user: {str(e)}"}), 500

        # Create Firestore User
        user_create_data = UserCreate(
            email=req_data['email'],
            password="temp", # Not used as we send reset link
            first_name=req_data.get('first_name', ''),
            last_name=req_data.get('last_name', ''),
            phone=req_data.get('phone', '')
        )
        
        # We need to bypass the password check in UserCreate or handle it. 
        # For now, let's assume UserService handles it or we manually create.
        # Actually UserService.create_user expects UserCreate which might require password.
        # Let's manually create the user doc here to be safe and flexible.
        
        user_dict = {
            'uid': user_record.uid,
            'email': req_data['email'],
            'first_name': req_data.get('first_name', ''),
            'last_name': req_data.get('last_name', ''),
            'phone': req_data.get('phone', ''),
            'role': req_data.get('role', 'User'), # Use requested role
            'status': 'approved',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'profile_image_url': None,
            'portfolio': req_data.get('portfolio', {})
        }
        
        db.collection('users').document(user_record.uid).set(user_dict)
        
        # Set Custom Claims
        set_user_role(user_record.uid, req_data.get('role', 'User'))

        # Update Request Status
        req_ref.update({
            'status': 'approved',
            'approved_at': datetime.utcnow(),
            'user_id': user_record.uid
        })

        # Send Welcome Email
        reset_link = firebase_admin_instance.auth.generate_password_reset_link(req_data['email'])
        email_service.send_welcome_email(req_data['email'], reset_link)

        return jsonify({'message': 'Account approved and user created successfully'}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
