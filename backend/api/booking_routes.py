"""
Booking API routes.
"""

from flask import Blueprint, request, jsonify, g
from pydantic import ValidationError as PydanticValidationError

from backend.core.auth import require_auth, require_client, require_talent
from backend.core.exceptions import ResourceNotFoundError, ValidationError
from backend.models.booking import BookingCreate, BookingUpdate, BookingNegotiation
from backend.services.booking_service import BookingService
from backend.services.payment_service import PaymentService
from backend.services.contract_service import ContractService
from backend.services.license_service import LicenseService

bookings_bp = Blueprint('bookings', __name__, url_prefix='/api/v1/bookings')


@bookings_bp.route('', methods=['POST'])
@require_auth
@require_client
async def create_booking():
    """Create a new booking (clients only)."""
    try:
        data = request.get_json()
        booking_data = BookingCreate(**data)
        
        booking = await BookingService.create_booking(g.user_id, booking_data)
        
        return jsonify({
            'message': 'Booking created successfully',
            'booking': booking
        }), 201
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except (ResourceNotFoundError, ValidationError) as e:
        return jsonify({'error': e.message}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>', methods=['GET'])
@require_auth
def get_booking(booking_id: str):
    """Get booking by ID."""
    try:
        booking = BookingService.get_booking(booking_id, g.user_id)
        return jsonify({'booking': booking}), 200
        
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>/respond', methods=['POST'])
@require_auth
@require_talent
async def respond_to_booking(booking_id: str):
    """Talent responds to booking."""
    try:
        data = request.get_json()
        response = BookingNegotiation(**data)
        
        booking = await BookingService.respond_to_booking(booking_id, g.user_id, response)
        
        return jsonify({
            'message': 'Response recorded',
            'booking': booking
        }), 200
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except (ResourceNotFoundError, ValidationError) as e:
        return jsonify({'error': e.message}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>', methods=['PATCH'])
@require_auth
def update_booking(booking_id: str):
    """Update booking."""
    try:
        data = request.get_json()
        update_data = BookingUpdate(**data)
        
        booking = BookingService.update_booking(booking_id, g.user_id, update_data)
        
        return jsonify({'booking': booking}), 200
        
    except PydanticValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except (ResourceNotFoundError, ValidationError) as e:
        return jsonify({'error': e.message}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>/cancel', methods=['POST'])
@require_auth
def cancel_booking(booking_id: str):
    """Cancel booking."""
    try:
        data = request.get_json()
        reason = data.get('reason')
        
        booking = BookingService.cancel_booking(booking_id, g.user_id, reason)
        
        return jsonify({
            'message': 'Booking cancelled',
            'booking': booking
        }), 200
        
    except (ResourceNotFoundError, ValidationError) as e:
        return jsonify({'error': e.message}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>/payment/escrow', methods=['POST'])
@require_auth
async def process_escrow_payment(booking_id: str):
    """Process escrow payment."""
    try:
        data = request.get_json()
        payment_method_id = data.get('payment_method_id')
        
        payment = await PaymentService.process_escrow_payment(booking_id, payment_method_id)
        
        return jsonify({
            'message': 'Escrow payment processed',
            'payment': payment
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>/payment/final', methods=['POST'])
@require_auth
async def process_final_payment(booking_id: str):
    """Process final payment."""
    try:
        data = request.get_json()
        payment_method_id = data.get('payment_method_id')
        
        payment = await PaymentService.process_final_payment(booking_id, payment_method_id)
        
        return jsonify({
            'message': 'Final payment processed',
            'payment': payment
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>/contract', methods=['POST'])
@require_auth
async def create_contract(booking_id: str):
    """Create contract for booking."""
    try:
        data = request.get_json()
        from backend.models.contract import ContractCreate
        contract_data = ContractCreate(**data)
        
        contract = await ContractService.create_contract(contract_data)
        
        return jsonify({
            'message': 'Contract created',
            'contract': contract
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/license/options', methods=['GET'])
@require_auth
def get_license_options():
    """Get available license options."""
    try:
        options = LicenseService.get_license_options()
        return jsonify(options), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bookings_bp.route('/<booking_id>/license', methods=['GET'])
@require_auth
def get_license_agreement(booking_id: str):
    """Get license agreement for a booking."""
    try:
        booking = BookingService.get_booking(booking_id, g.user_id)
        
        # In a real app, we'd fetch talent and client names properly
        # For now, using placeholders or data from booking if available
        agreement = LicenseService.generate_license_agreement(
            booking_id=booking_id,
            usage_rights=booking.get('usage_rights', {}),
            talent_name="Talent Name", # Placeholder
            client_name="Client Name"  # Placeholder
        )
        
        return jsonify({'agreement': agreement}), 200
    except ResourceNotFoundError as e:
        return jsonify({'error': e.message}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

