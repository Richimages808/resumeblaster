"""
Dispute service for managing disputes and resolutions.
Handles dispute creation, admin review, and resolution actions.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import logging

from backend.core.firebase_admin import db
from backend.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    AuthorizationError
)
from backend.models.dispute import (
    DisputeCreate,
    DisputeResolution,
    DisputeStatus,
    ResolutionAction
)
from backend.services.payment_service import PaymentService
from backend.services.user_service import UserService

logger = logging.getLogger(__name__)


class DisputeService:
    """Service for dispute management operations."""
    
    DISPUTES_COLLECTION = 'disputes'
    BOOKINGS_COLLECTION = 'bookings'
    
    @staticmethod
    async def create_dispute(
        user_id: str,
        dispute_data: DisputeCreate
    ) -> Dict[str, Any]:
        """
        Create a new dispute.
        
        Args:
            user_id: User creating the dispute.
            dispute_data: Dispute creation data.
        
        Returns:
            dict: Created dispute data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            AuthorizationError: If user is not a participant.
        """
        try:
            # Get booking
            booking_ref = db.collection(DisputeService.BOOKINGS_COLLECTION).document(dispute_data.booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", dispute_data.booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Check authorization
            if user_id != booking_data['client_id'] and user_id not in booking_data['talent_ids']:
                raise AuthorizationError("Only booking participants can raise disputes")
            
            # Determine who dispute is against
            if user_id == booking_data['client_id']:
                raised_against = booking_data['talent_ids'][0]  # Simplified
            else:
                raised_against = booking_data['client_id']
            
            # Create dispute
            dispute_ref = db.collection(DisputeService.DISPUTES_COLLECTION).document()
            dispute_id = dispute_ref.id
            
            dispute_dict = {
                'dispute_id': dispute_id,
                'booking_id': dispute_data.booking_id,
                'raised_by': user_id,
                'raised_against': raised_against,
                'reason': dispute_data.reason.value,
                'description': dispute_data.description,
                'evidence_urls': dispute_data.evidence_urls or [],
                'status': DisputeStatus.OPEN.value,
                'created_at': datetime.utcnow(),
                'resolved_at': None,
                'resolution': None
            }
            
            dispute_ref.set(dispute_dict)
            
            # Update booking status
            booking_ref.update({
                'status': 'disputed',
                'dispute_id': dispute_id,
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Dispute created: {dispute_id} for booking {dispute_data.booking_id}")
            
            # TODO: Notify admin and other party
            
            return dispute_dict
            
        except (ResourceNotFoundError, AuthorizationError):
            raise
        except Exception as e:
            logger.error(f"Failed to create dispute: {str(e)}")
            raise
    
    @staticmethod
    def get_dispute(dispute_id: str) -> Dict[str, Any]:
        """
        Get dispute by ID.
        
        Args:
            dispute_id: Dispute ID.
        
        Returns:
            dict: Dispute data.
        
        Raises:
            ResourceNotFoundError: If dispute doesn't exist.
        """
        try:
            dispute_ref = db.collection(DisputeService.DISPUTES_COLLECTION).document(dispute_id)
            dispute_doc = dispute_ref.get()
            
            if not dispute_doc.exists:
                raise ResourceNotFoundError("Dispute", dispute_id)
            
            return dispute_doc.to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get dispute {dispute_id}: {str(e)}")
            raise
    
    @staticmethod
    async def resolve_dispute(
        dispute_id: str,
        admin_id: str,
        resolution_data: DisputeResolution
    ) -> Dict[str, Any]:
        """
        Resolve a dispute (admin only).
        
        Args:
            dispute_id: Dispute ID.
            admin_id: Admin resolving the dispute.
            resolution_data: Resolution data.
        
        Returns:
            dict: Updated dispute data.
        
        Raises:
            ResourceNotFoundError: If dispute doesn't exist.
        """
        try:
            dispute_ref = db.collection(DisputeService.DISPUTES_COLLECTION).document(dispute_id)
            dispute_doc = dispute_ref.get()
            
            if not dispute_doc.exists:
                raise ResourceNotFoundError("Dispute", dispute_id)
            
            dispute_data = dispute_doc.to_dict()
            booking_id = dispute_data['booking_id']
            
            # Process resolution action
            if resolution_data.action in [ResolutionAction.REFUND, ResolutionAction.PARTIAL_REFUND]:
                # Process refund
                await PaymentService.process_refund(
                    booking_id,
                    resolution_data.refund_amount,
                    f"Dispute resolution: {resolution_data.notes}"
                )
            
            elif resolution_data.action == ResolutionAction.SUSPENSION:
                # Suspend user
                user_to_suspend = dispute_data['raised_against']
                UserService.suspend_user(
                    user_to_suspend,
                    f"Dispute resolution: {resolution_data.notes}"
                )
            
            # Update dispute
            dispute_ref.update({
                'status': DisputeStatus.RESOLVED.value,
                'resolved_at': datetime.utcnow(),
                'resolved_by': admin_id,
                'resolution': {
                    'action': resolution_data.action.value,
                    'refund_amount': resolution_data.refund_amount,
                    'suspension_days': resolution_data.suspension_days,
                    'notes': resolution_data.notes
                },
                'updated_at': datetime.utcnow()
            })
            
            # Update booking status
            booking_ref = db.collection(DisputeService.BOOKINGS_COLLECTION).document(booking_id)
            booking_ref.update({
                'status': 'cancelled' if resolution_data.action == ResolutionAction.REFUND else 'completed',
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Dispute {dispute_id} resolved by admin {admin_id}")
            
            # TODO: Notify all parties
            
            return dispute_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to resolve dispute {dispute_id}: {str(e)}")
            raise
    
    @staticmethod
    def list_disputes(
        status: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        List all disputes (admin only).
        
        Args:
            status: Filter by status.
            limit: Maximum results.
        
        Returns:
            list: List of disputes.
        """
        try:
            query = db.collection(DisputeService.DISPUTES_COLLECTION)
            
            if status:
                query = query.where('status', '==', status)
            
            query = query.limit(limit).order_by('created_at', direction='DESCENDING')
            
            disputes = [doc.to_dict() for doc in query.stream()]
            
            return disputes
            
        except Exception as e:
            logger.error(f"Failed to list disputes: {str(e)}")
            raise
