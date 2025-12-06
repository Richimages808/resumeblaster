"""
Booking service for managing bookings and shoot coordination.
Handles booking creation, negotiation, confirmation, and lifecycle management.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

from backend.core.firebase_admin import db
from backend.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    AuthorizationError,
    ConflictError
)
from backend.models.booking import (
    BookingCreate,
    BookingUpdate,
    BookingStatus,
    BookingNegotiation,
    TalentBookingResponse,
    ShootDetails
)
from backend.config import config

logger = logging.getLogger(__name__)


class BookingService:
    """Service for booking management operations."""
    
    BOOKINGS_COLLECTION = 'bookings'
    USERS_COLLECTION = 'users'
    
    @staticmethod
    def _calculate_budget_breakdown(total: float, upfront_percentage: int) -> Dict[str, float]:
        """
        Calculate budget breakdown with platform fee.
        
        Args:
            total: Total booking amount.
            upfront_percentage: Upfront payment percentage (10-50%).
        
        Returns:
            dict: Budget breakdown with all amounts.
        """
        escrow_amount = total * (upfront_percentage / 100)
        remaining_amount = total - escrow_amount
        platform_fee = total * (config.PLATFORM_FEE_PERCENTAGE / 100)
        talent_payout = total - platform_fee
        
        return {
            'total': total,
            'upfront_percentage': upfront_percentage,
            'escrow_amount': round(escrow_amount, 2),
            'remaining_amount': round(remaining_amount, 2),
            'platform_fee': round(platform_fee, 2),
            'talent_payout': round(talent_payout, 2)
        }
    
    @staticmethod
    async def create_booking(client_id: str, booking_data: BookingCreate) -> Dict[str, Any]:
        """
        Create a new booking.
        
        Args:
            client_id: Client's user ID.
            booking_data: Booking creation data.
        
        Returns:
            dict: Created booking data.
        
        Raises:
            ResourceNotFoundError: If client or talent doesn't exist.
            ValidationError: If talent is not approved or available.
        """
        try:
            # Verify client exists and is verified
            client_ref = db.collection(BookingService.USERS_COLLECTION).document(client_id)
            client_doc = client_ref.get()
            
            if not client_doc.exists:
                raise ResourceNotFoundError("Client", client_id)
            
            client_data = client_doc.to_dict()
            if client_data.get('role') != 'client':
                raise AuthorizationError("Only verified clients can create bookings")
            
            # Verify all talent exist and are approved
            for talent_id in booking_data.talent_ids:
                talent_ref = db.collection(BookingService.USERS_COLLECTION).document(talent_id)
                talent_doc = talent_ref.get()
                
                if not talent_doc.exists:
                    raise ResourceNotFoundError("Talent", talent_id)
                
                talent_data = talent_doc.to_dict()
                if talent_data.get('role') != 'talent':
                    raise ValidationError(f"User {talent_id} is not approved talent")
                if talent_data.get('status') != 'approved':
                    raise ValidationError(f"Talent {talent_id} is not approved")
            
            # Calculate budget breakdown
            budget = BookingService._calculate_budget_breakdown(
                booking_data.total_budget,
                booking_data.upfront_percentage
            )
            
            # Create booking document
            booking_ref = db.collection(BookingService.BOOKINGS_COLLECTION).document()
            booking_id = booking_ref.id
            
            booking_dict = {
                'booking_id': booking_id,
                'client_id': client_id,
                'talent_ids': booking_data.talent_ids,
                'status': BookingStatus.PENDING.value,
                'shoot_date': booking_data.shoot_date.isoformat(),
                'location': booking_data.location.dict(),
                'budget': budget,
                'payment_terms': booking_data.payment_terms,
                'description': booking_data.description,
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow(),
                'call_sheet_url': None,
                'contract_url': None,
                'talent_responses': {}  # {talent_id: {response, timestamp}}
            }

            # Handle Digital Signature
            if booking_data.signature:
                from backend.services.license_service import LicenseService
                
                # Fetch talent name (using first talent for now)
                talent_name = "Talent"
                if booking_data.talent_ids:
                    talent_doc = db.collection(BookingService.USERS_COLLECTION).document(booking_data.talent_ids[0]).get()
                    if talent_doc.exists:
                        talent_name = talent_doc.to_dict().get('display_name', 'Talent')

                pdf_url = LicenseService.generate_pdf_agreement(
                    booking_id=booking_id,
                    usage_rights=booking_data.usage_rights.dict() if booking_data.usage_rights else {},
                    talent_name=talent_name,
                    client_name=client_data.get('display_name', 'Client'),
                    signature_data=booking_data.signature.dict()
                )
                
                booking_dict['signature'] = booking_data.signature.dict()
                booking_dict['signature']['agreement_pdf_url'] = pdf_url
                booking_dict['contract_url'] = pdf_url # Also set as contract URL
            
            booking_ref.set(booking_dict)
            
            # Add booking reference to client's bookings subcollection
            client_ref.collection('bookings').document(booking_id).set({
                'booking_id': booking_id,
                'created_at': datetime.utcnow()
            })
            
            # Add booking reference to each talent's bookings subcollection
            for talent_id in booking_data.talent_ids:
                talent_ref = db.collection(BookingService.USERS_COLLECTION).document(talent_id)
                talent_ref.collection('bookings').document(booking_id).set({
                    'booking_id': booking_id,
                    'created_at': datetime.utcnow()
                })
            
            logger.info(f"Booking created: {booking_id} by client {client_id}")
            
            # TODO: Send notifications to talent
            
            return booking_dict
            
        except (ResourceNotFoundError, ValidationError, AuthorizationError):
            raise
        except Exception as e:
            logger.error(f"Failed to create booking: {str(e)}")
            raise
    
    @staticmethod
    def get_booking(booking_id: str, user_id: str) -> Dict[str, Any]:
        """
        Get booking by ID.
        
        Args:
            booking_id: Booking ID.
            user_id: User requesting the booking (for authorization).
        
        Returns:
            dict: Booking data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            AuthorizationError: If user is not a participant.
        """
        try:
            booking_ref = db.collection(BookingService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Check authorization
            if user_id != booking_data['client_id'] and user_id not in booking_data['talent_ids']:
                # Check if user is admin
                user_ref = db.collection(BookingService.USERS_COLLECTION).document(user_id)
                user_doc = user_ref.get()
                if user_doc.exists:
                    user_data = user_doc.to_dict()
                    if user_data.get('role') not in ['admin', 'super_admin']:
                        raise AuthorizationError("You don't have access to this booking")
                else:
                    raise AuthorizationError("You don't have access to this booking")
            
            return booking_data
            
        except (ResourceNotFoundError, AuthorizationError):
            raise
        except Exception as e:
            logger.error(f"Failed to get booking {booking_id}: {str(e)}")
            raise
    
    @staticmethod
    async def respond_to_booking(
        booking_id: str,
        talent_id: str,
        response: BookingNegotiation
    ) -> Dict[str, Any]:
        """
        Talent responds to booking request.
        
        Args:
            booking_id: Booking ID.
            talent_id: Talent's user ID.
            response: Talent's response (accept/decline/negotiate).
        
        Returns:
            dict: Updated booking data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            AuthorizationError: If user is not invited talent.
        """
        try:
            booking_ref = db.collection(BookingService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Check if talent is invited
            if talent_id not in booking_data['talent_ids']:
                raise AuthorizationError("You are not invited to this booking")
            
            # Record talent response
            talent_responses = booking_data.get('talent_responses', {})
            talent_responses[talent_id] = {
                'response': response.response_type.value,
                'counter_offer': response.counter_offer,
                'message': response.message,
                'timestamp': datetime.utcnow()
            }
            
            booking_ref.update({
                'talent_responses': talent_responses,
                'updated_at': datetime.utcnow()
            })
            
            # If all talent accepted, update status
            if response.response_type == TalentBookingResponse.ACCEPT:
                all_accepted = all(
                    resp.get('response') == 'accept'
                    for resp in talent_responses.values()
                )
                
                if all_accepted and len(talent_responses) == len(booking_data['talent_ids']):
                    # All talent accepted - ready for client confirmation
                    booking_ref.update({
                        'status': BookingStatus.CONFIRMED.value,
                        'updated_at': datetime.utcnow()
                    })
            
            logger.info(
                f"Talent {talent_id} responded to booking {booking_id}: "
                f"{response.response_type.value}"
            )
            
            # TODO: Send notification to client
            
            return booking_ref.get().to_dict()
            
        except (ResourceNotFoundError, AuthorizationError):
            raise
        except Exception as e:
            logger.error(f"Failed to respond to booking {booking_id}: {str(e)}")
            raise
    
    @staticmethod
    def update_booking(
        booking_id: str,
        client_id: str,
        update_data: BookingUpdate
    ) -> Dict[str, Any]:
        """
        Update booking details (client only).
        
        Args:
            booking_id: Booking ID.
            client_id: Client's user ID.
            update_data: Updated booking data.
        
        Returns:
            dict: Updated booking data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            AuthorizationError: If user is not the client.
        """
        try:
            booking_ref = db.collection(BookingService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Check authorization
            if booking_data['client_id'] != client_id:
                raise AuthorizationError("Only the client can update this booking")
            
            # Build update dict
            update_dict = {}
            
            if update_data.shoot_date:
                update_dict['shoot_date'] = update_data.shoot_date.isoformat()
            if update_data.location:
                update_dict['location'] = update_data.location.dict()
            if update_data.description is not None:
                update_dict['description'] = update_data.description
            
            update_dict['updated_at'] = datetime.utcnow()
            
            booking_ref.update(update_dict)
            
            logger.info(f"Booking {booking_id} updated by client {client_id}")
            
            return booking_ref.get().to_dict()
            
        except (ResourceNotFoundError, AuthorizationError):
            raise
        except Exception as e:
            logger.error(f"Failed to update booking {booking_id}: {str(e)}")
            raise
    
    @staticmethod
    def cancel_booking(booking_id: str, user_id: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancel a booking.
        
        Args:
            booking_id: Booking ID.
            user_id: User cancelling the booking.
            reason: Cancellation reason.
        
        Returns:
            dict: Updated booking data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            AuthorizationError: If user is not a participant.
        """
        try:
            booking_ref = db.collection(BookingService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Check authorization
            if user_id != booking_data['client_id'] and user_id not in booking_data['talent_ids']:
                raise AuthorizationError("Only participants can cancel this booking")
            
            booking_ref.update({
                'status': BookingStatus.CANCELLED.value,
                'cancelled_by': user_id,
                'cancellation_reason': reason,
                'cancelled_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Booking {booking_id} cancelled by {user_id}")
            
            # TODO: Process refunds if payment was made
            # TODO: Send notifications to all participants
            
            return booking_ref.get().to_dict()
            
        except (ResourceNotFoundError, AuthorizationError):
            raise
        except Exception as e:
            logger.error(f"Failed to cancel booking {booking_id}: {str(e)}")
            raise
    
    @staticmethod
    def list_user_bookings(
        user_id: str,
        status: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        List bookings for a user.
        
        Args:
            user_id: User's ID.
            status: Optional status filter.
            limit: Maximum results to return.
        
        Returns:
            list: List of bookings.
        """
        try:
            # Get booking IDs from user's bookings subcollection
            user_ref = db.collection(BookingService.USERS_COLLECTION).document(user_id)
            booking_refs = user_ref.collection('bookings').limit(limit).stream()
            
            booking_ids = [ref.to_dict()['booking_id'] for ref in booking_refs]
            
            # Get full booking data
            bookings = []
            for booking_id in booking_ids:
                booking_ref = db.collection(BookingService.BOOKINGS_COLLECTION).document(booking_id)
                booking_doc = booking_ref.get()
                
                if booking_doc.exists:
                    booking_data = booking_doc.to_dict()
                    
                    # Apply status filter
                    if status and booking_data.get('status') != status:
                        continue
                    
                    bookings.append(booking_data)
            
            return bookings
            
        except Exception as e:
            logger.error(f"Failed to list bookings for user {user_id}: {str(e)}")
            raise
