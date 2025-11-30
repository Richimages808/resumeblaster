"""
Contract service for managing legal agreements and e-signatures.
Handles contract generation, signature collection, and document storage.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
import logging
import uuid

from backend.core.firebase_admin import db, bucket
from backend.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    AuthorizationError
)
from backend.models.contract import (
    ContractCreate,
    ContractStatus,
    ContractType,
    SignatureRequest
)

logger = logging.getLogger(__name__)


class ContractService:
    """Service for contract management operations."""
    
    CONTRACTS_COLLECTION = 'contracts'
    BOOKINGS_COLLECTION = 'bookings'
    
    @staticmethod
    def _generate_contract_text(
        booking_data: Dict[str, Any],
        contract_type: ContractType,
        custom_terms: Optional[str] = None
    ) -> str:
        """
        Generate contract text based on booking data and type.
        
        Args:
            booking_data: Booking information.
            contract_type: Type of contract.
            custom_terms: Custom terms to include.
        
        Returns:
            str: Generated contract text.
        """
        # This is a simplified example - in production, use a template engine
        
        if contract_type == ContractType.USAGE_AGREEMENT:
            contract_text = f"""
USAGE AGREEMENT

This Usage Agreement ("Agreement") is entered into on {datetime.utcnow().strftime('%B %d, %Y')}

BOOKING DETAILS:
- Booking ID: {booking_data['booking_id']}
- Shoot Date: {booking_data['shoot_date']}
- Location: {booking_data['location']['address']}
- Total Budget: ${booking_data['budget']['total']}

USAGE RIGHTS:
The Client is granted the following usage rights for images created during this shoot:
{custom_terms or 'Standard commercial usage rights for a period of 12 months.'}

PAYMENT TERMS:
- Upfront Payment: ${booking_data['budget']['escrow_amount']}
- Final Payment: ${booking_data['budget']['remaining_amount']}
- Payment Terms: {booking_data['payment_terms']} days

TALENT COMPENSATION:
- Total Talent Payout: ${booking_data['budget']['talent_payout']}
- Platform Fee: ${booking_data['budget']['platform_fee']} ({booking_data['budget'].get('platform_fee_percentage', 15)}%)

By signing below, all parties agree to the terms outlined in this agreement.
"""
        
        elif contract_type == ContractType.MODEL_RELEASE:
            contract_text = f"""
MODEL RELEASE FORM

I hereby grant permission to the Client to use my likeness in photographs, video, or other media
for the purposes outlined in Booking ID: {booking_data['booking_id']}.

SHOOT DETAILS:
- Date: {booking_data['shoot_date']}
- Location: {booking_data['location']['address']}

USAGE RIGHTS:
{custom_terms or 'The Client may use the images for commercial purposes.'}

I understand that I will be compensated as outlined in the booking agreement.

By signing below, I acknowledge that I have read and agree to this release.
"""
        
        else:  # NDA
            contract_text = f"""
NON-DISCLOSURE AGREEMENT

This Non-Disclosure Agreement is entered into in connection with Booking ID: {booking_data['booking_id']}.

All parties agree to maintain confidentiality regarding:
- Shoot details and creative concepts
- Client information and business practices
- Any proprietary information shared during the shoot

{custom_terms or ''}

This agreement remains in effect for a period of 2 years from the shoot date.
"""
        
        return contract_text
    
    @staticmethod
    async def create_contract(contract_data: ContractCreate) -> Dict[str, Any]:
        """
        Create a new contract for a booking.
        
        Args:
            contract_data: Contract creation data.
        
        Returns:
            dict: Created contract data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
        """
        try:
            # Get booking data
            booking_ref = db.collection(ContractService.BOOKINGS_COLLECTION).document(contract_data.booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", contract_data.booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Generate contract text
            contract_text = ContractService._generate_contract_text(
                booking_data,
                contract_data.contract_type,
                contract_data.terms
            )
            
            # Create contract document
            contract_ref = db.collection(ContractService.CONTRACTS_COLLECTION).document()
            contract_id = contract_ref.id
            
            contract_dict = {
                'contract_id': contract_id,
                'booking_id': contract_data.booking_id,
                'contract_type': contract_data.contract_type.value,
                'status': ContractStatus.PENDING_SIGNATURE.value,
                'terms': contract_text,
                'usage_rights': contract_data.usage_rights,
                'created_at': datetime.utcnow(),
                'signed_at': None,
                'signatures': [],
                'signature_requests': [req.dict() for req in contract_data.signature_requests],
                'document_url': None
            }
            
            contract_ref.set(contract_dict)
            
            # Update booking with contract reference
            booking_ref.update({
                'contract_id': contract_id,
                'contract_url': f'/contracts/{contract_id}',
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Contract created: {contract_id} for booking {contract_data.booking_id}")
            
            # TODO: Send signature requests to all parties
            
            return contract_dict
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to create contract: {str(e)}")
            raise
    
    @staticmethod
    def get_contract(contract_id: str) -> Dict[str, Any]:
        """
        Get contract by ID.
        
        Args:
            contract_id: Contract ID.
        
        Returns:
            dict: Contract data.
        
        Raises:
            ResourceNotFoundError: If contract doesn't exist.
        """
        try:
            contract_ref = db.collection(ContractService.CONTRACTS_COLLECTION).document(contract_id)
            contract_doc = contract_ref.get()
            
            if not contract_doc.exists:
                raise ResourceNotFoundError("Contract", contract_id)
            
            return contract_doc.to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get contract {contract_id}: {str(e)}")
            raise
    
    @staticmethod
    async def sign_contract(
        contract_id: str,
        signer_id: str,
        signature_data: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Sign a contract.
        
        Args:
            contract_id: Contract ID.
            signer_id: ID of the user signing.
            signature_data: Optional signature image data.
        
        Returns:
            dict: Updated contract data.
        
        Raises:
            ResourceNotFoundError: If contract doesn't exist.
            ValidationError: If signer is not authorized.
        """
        try:
            contract_ref = db.collection(ContractService.CONTRACTS_COLLECTION).document(contract_id)
            contract_doc = contract_ref.get()
            
            if not contract_doc.exists:
                raise ResourceNotFoundError("Contract", contract_id)
            
            contract_data = contract_doc.to_dict()
            
            # Check if signer is authorized
            signature_requests = contract_data.get('signature_requests', [])
            authorized = any(req['signer_id'] == signer_id for req in signature_requests)
            
            if not authorized:
                raise ValidationError("You are not authorized to sign this contract")
            
            # Check if already signed
            signatures = contract_data.get('signatures', [])
            already_signed = any(sig['signer_id'] == signer_id for sig in signatures)
            
            if already_signed:
                raise ValidationError("You have already signed this contract")
            
            # Store signature
            signature_url = None
            if signature_data:
                # Upload signature image to Firebase Storage
                signature_filename = f"signatures/{contract_id}_{signer_id}_{uuid.uuid4()}.png"
                blob = bucket.blob(signature_filename)
                blob.upload_from_string(signature_data, content_type='image/png')
                signature_url = blob.public_url
            
            # Add signature
            signatures.append({
                'signer_id': signer_id,
                'signed_at': datetime.utcnow(),
                'signature_url': signature_url
            })
            
            # Check if all parties have signed
            all_signed = len(signatures) == len(signature_requests)
            
            update_dict = {
                'signatures': signatures,
                'updated_at': datetime.utcnow()
            }
            
            if all_signed:
                update_dict['status'] = ContractStatus.SIGNED.value
                update_dict['signed_at'] = datetime.utcnow()
            
            contract_ref.update(update_dict)
            
            logger.info(f"Contract {contract_id} signed by {signer_id}")
            
            # If all signed, update booking status
            if all_signed:
                booking_id = contract_data['booking_id']
                booking_ref = db.collection(ContractService.BOOKINGS_COLLECTION).document(booking_id)
                booking_ref.update({
                    'contract_signed': True,
                    'contract_signed_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                })
            
            return contract_ref.get().to_dict()
            
        except (ResourceNotFoundError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Failed to sign contract {contract_id}: {str(e)}")
            raise
    
    @staticmethod
    async def generate_call_sheet(booking_id: str) -> Dict[str, Any]:
        """
        Generate call sheet for a booking.
        
        Args:
            booking_id: Booking ID.
        
        Returns:
            dict: Call sheet data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
        """
        try:
            booking_ref = db.collection(ContractService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Generate call sheet content
            call_sheet_text = f"""
CALL SHEET
Booking ID: {booking_id}

SHOOT DATE: {booking_data['shoot_date']}
LOCATION: {booking_data['location']['address']}

TALENT:
"""
            
            # Add talent information
            for talent_id in booking_data['talent_ids']:
                # Get talent info (simplified - would fetch from Firestore)
                call_sheet_text += f"- Talent ID: {talent_id}\n"
            
            call_sheet_text += f"""

BUDGET: ${booking_data['budget']['total']}

SPECIAL INSTRUCTIONS:
{booking_data.get('description', 'N/A')}

Please arrive on time and bring all necessary equipment.
"""
            
            # Store call sheet (in production, generate PDF)
            call_sheet_filename = f"call_sheets/{booking_id}_callsheet.txt"
            blob = bucket.blob(call_sheet_filename)
            blob.upload_from_string(call_sheet_text, content_type='text/plain')
            call_sheet_url = blob.public_url
            
            # Update booking
            booking_ref.update({
                'call_sheet_url': call_sheet_url,
                'call_sheet_generated_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Call sheet generated for booking {booking_id}")
            
            return {
                'booking_id': booking_id,
                'call_sheet_url': call_sheet_url,
                'content': call_sheet_text
            }
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to generate call sheet for {booking_id}: {str(e)}")
            raise
