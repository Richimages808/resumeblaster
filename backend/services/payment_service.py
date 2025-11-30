"""
Payment service for managing payments and Stripe Connect integration.
Handles escrow payments, final payments, platform fee collection, and payouts.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import stripe

from backend.core.firebase_admin import db
from backend.core.exceptions import (
    ResourceNotFoundError,
    PaymentError,
    ExternalServiceError,
    ValidationError
)
from backend.models.payment import PaymentCreate, PaymentStatus, PaymentType
from backend.config import config

logger = logging.getLogger(__name__)

# Initialize Stripe
stripe.api_key = config.STRIPE_SECRET_KEY


class PaymentService:
    """Service for payment processing and Stripe Connect management."""
    
    PAYMENTS_COLLECTION = 'payments'
    BOOKINGS_COLLECTION = 'bookings'
    USERS_COLLECTION = 'users'
    
    @staticmethod
    async def create_stripe_connect_account(user_id: str, email: str) -> Dict[str, Any]:
        """
        Create a Stripe Connect Express account for talent.
        
        Args:
            user_id: Talent's user ID.
            email: Talent's email address.
        
        Returns:
            dict: Stripe Connect account data.
        
        Raises:
            ExternalServiceError: If Stripe API fails.
        """
        try:
            # Create Stripe Connect Express account
            account = stripe.Account.create(
                type='express',
                country='US',
                email=email,
                capabilities={
                    'card_payments': {'requested': True},
                    'transfers': {'requested': True},
                },
                business_type='individual',
                metadata={'user_id': user_id}
            )
            
            # Store account info in Firestore
            user_ref = db.collection(PaymentService.USERS_COLLECTION).document(user_id)
            user_ref.update({
                'stripe_connect_account_id': account.id,
                'stripe_account_created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Stripe Connect account created for user {user_id}: {account.id}")
            
            return {
                'account_id': account.id,
                'user_id': user_id,
                'account_type': 'express',
                'charges_enabled': account.charges_enabled,
                'payouts_enabled': account.payouts_enabled
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Failed to create Stripe Connect account: {str(e)}")
            raise ExternalServiceError("Stripe", str(e))
        except Exception as e:
            logger.error(f"Failed to create Stripe Connect account: {str(e)}")
            raise
    
    @staticmethod
    async def create_account_link(user_id: str) -> str:
        """
        Create an account link for Stripe Connect onboarding.
        
        Args:
            user_id: Talent's user ID.
        
        Returns:
            str: Account link URL for onboarding.
        
        Raises:
            ResourceNotFoundError: If user doesn't have Stripe account.
            ExternalServiceError: If Stripe API fails.
        """
        try:
            user_ref = db.collection(PaymentService.USERS_COLLECTION).document(user_id)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", user_id)
            
            user_data = user_doc.to_dict()
            account_id = user_data.get('stripe_connect_account_id')
            
            if not account_id:
                raise ValidationError("User does not have a Stripe Connect account")
            
            # Create account link
            account_link = stripe.AccountLink.create(
                account=account_id,
                refresh_url='https://yourplatform.com/connect/refresh',
                return_url='https://yourplatform.com/connect/return',
                type='account_onboarding',
            )
            
            return account_link.url
            
        except (ResourceNotFoundError, ValidationError):
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Failed to create account link: {str(e)}")
            raise ExternalServiceError("Stripe", str(e))
        except Exception as e:
            logger.error(f"Failed to create account link: {str(e)}")
            raise
    
    @staticmethod
    async def process_escrow_payment(
        booking_id: str,
        payment_method_id: str
    ) -> Dict[str, Any]:
        """
        Process escrow payment (upfront amount).
        
        Args:
            booking_id: Booking ID.
            payment_method_id: Stripe payment method ID.
        
        Returns:
            dict: Payment data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            PaymentError: If payment processing fails.
        """
        try:
            booking_ref = db.collection(PaymentService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            budget = booking_data['budget']
            escrow_amount = budget['escrow_amount']
            
            # Create payment intent
            payment_intent = stripe.PaymentIntent.create(
                amount=int(escrow_amount * 100),  # Convert to cents
                currency='usd',
                payment_method=payment_method_id,
                confirm=True,
                metadata={
                    'booking_id': booking_id,
                    'payment_type': PaymentType.ESCROW.value
                },
                description=f"Escrow payment for booking {booking_id}"
            )
            
            # Create payment record
            payment_ref = db.collection(PaymentService.PAYMENTS_COLLECTION).document()
            payment_id = payment_ref.id
            
            payment_dict = {
                'payment_id': payment_id,
                'booking_id': booking_id,
                'amount': escrow_amount,
                'payment_type': PaymentType.ESCROW.value,
                'status': PaymentStatus.COMPLETED.value if payment_intent.status == 'succeeded' else PaymentStatus.PROCESSING.value,
                'stripe_payment_intent_id': payment_intent.id,
                'created_at': datetime.utcnow(),
                'completed_at': datetime.utcnow() if payment_intent.status == 'succeeded' else None
            }
            
            payment_ref.set(payment_dict)
            
            # Update booking status
            if payment_intent.status == 'succeeded':
                booking_ref.update({
                    'escrow_paid': True,
                    'escrow_payment_id': payment_id,
                    'updated_at': datetime.utcnow()
                })
            
            logger.info(f"Escrow payment processed for booking {booking_id}: ${escrow_amount}")
            
            return payment_dict
            
        except ResourceNotFoundError:
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Stripe payment failed: {str(e)}")
            raise PaymentError(f"Payment failed: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to process escrow payment: {str(e)}")
            raise
    
    @staticmethod
    async def process_final_payment(
        booking_id: str,
        payment_method_id: str
    ) -> Dict[str, Any]:
        """
        Process final payment (remaining amount).
        
        Args:
            booking_id: Booking ID.
            payment_method_id: Stripe payment method ID.
        
        Returns:
            dict: Payment data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            PaymentError: If payment processing fails.
        """
        try:
            booking_ref = db.collection(PaymentService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            budget = booking_data['budget']
            remaining_amount = budget['remaining_amount']
            
            # Create payment intent
            payment_intent = stripe.PaymentIntent.create(
                amount=int(remaining_amount * 100),  # Convert to cents
                currency='usd',
                payment_method=payment_method_id,
                confirm=True,
                metadata={
                    'booking_id': booking_id,
                    'payment_type': PaymentType.FINAL.value
                },
                description=f"Final payment for booking {booking_id}"
            )
            
            # Create payment record
            payment_ref = db.collection(PaymentService.PAYMENTS_COLLECTION).document()
            payment_id = payment_ref.id
            
            payment_dict = {
                'payment_id': payment_id,
                'booking_id': booking_id,
                'amount': remaining_amount,
                'payment_type': PaymentType.FINAL.value,
                'status': PaymentStatus.COMPLETED.value if payment_intent.status == 'succeeded' else PaymentStatus.PROCESSING.value,
                'stripe_payment_intent_id': payment_intent.id,
                'created_at': datetime.utcnow(),
                'completed_at': datetime.utcnow() if payment_intent.status == 'succeeded' else None
            }
            
            payment_ref.set(payment_dict)
            
            # Update booking status
            if payment_intent.status == 'succeeded':
                booking_ref.update({
                    'final_payment_paid': True,
                    'final_payment_id': payment_id,
                    'status': 'completed',
                    'updated_at': datetime.utcnow()
                })
                
                # Schedule payout to talent
                await PaymentService._schedule_payout(booking_id)
            
            logger.info(f"Final payment processed for booking {booking_id}: ${remaining_amount}")
            
            return payment_dict
            
        except ResourceNotFoundError:
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Stripe payment failed: {str(e)}")
            raise PaymentError(f"Payment failed: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to process final payment: {str(e)}")
            raise
    
    @staticmethod
    async def _schedule_payout(booking_id: str) -> None:
        """
        Schedule payout to talent after payment terms.
        
        Args:
            booking_id: Booking ID.
        """
        try:
            booking_ref = db.collection(PaymentService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                return
            
            booking_data = booking_doc.to_dict()
            payment_terms = booking_data.get('payment_terms', 30)
            payout_date = datetime.utcnow() + timedelta(days=payment_terms)
            
            # Store payout schedule
            booking_ref.update({
                'payout_scheduled_date': payout_date,
                'payout_status': 'scheduled',
                'updated_at': datetime.utcnow()
            })
            
            logger.info(
                f"Payout scheduled for booking {booking_id} on "
                f"{payout_date.strftime('%Y-%m-%d')}"
            )
            
            # TODO: Create background task to process payout on scheduled date
            
        except Exception as e:
            logger.error(f"Failed to schedule payout for booking {booking_id}: {str(e)}")
    
    @staticmethod
    async def process_payout(booking_id: str) -> Dict[str, Any]:
        """
        Process payout to talent (called by background task).
        
        Args:
            booking_id: Booking ID.
        
        Returns:
            dict: Payout data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            PaymentError: If payout processing fails.
        """
        try:
            booking_ref = db.collection(PaymentService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            budget = booking_data['budget']
            talent_payout = budget['talent_payout']  # Already has 15% fee deducted
            talent_ids = booking_data['talent_ids']
            
            # Calculate payout per talent (split equally)
            payout_per_talent = talent_payout / len(talent_ids)
            
            payouts = []
            
            for talent_id in talent_ids:
                # Get talent's Stripe Connect account
                talent_ref = db.collection(PaymentService.USERS_COLLECTION).document(talent_id)
                talent_doc = talent_ref.get()
                
                if not talent_doc.exists:
                    logger.warning(f"Talent {talent_id} not found, skipping payout")
                    continue
                
                talent_data = talent_doc.to_dict()
                stripe_account_id = talent_data.get('stripe_connect_account_id')
                
                if not stripe_account_id:
                    logger.warning(f"Talent {talent_id} has no Stripe account, skipping payout")
                    continue
                
                # Create transfer to talent's Stripe Connect account
                transfer = stripe.Transfer.create(
                    amount=int(payout_per_talent * 100),  # Convert to cents
                    currency='usd',
                    destination=stripe_account_id,
                    metadata={
                        'booking_id': booking_id,
                        'talent_id': talent_id
                    },
                    description=f"Payout for booking {booking_id}"
                )
                
                payouts.append({
                    'talent_id': talent_id,
                    'amount': payout_per_talent,
                    'transfer_id': transfer.id,
                    'status': 'completed'
                })
                
                # Update talent stats
                talent_profile_ref = talent_ref.collection('talentProfile').document('profile')
                talent_profile_doc = talent_profile_ref.get()
                
                if talent_profile_doc.exists:
                    talent_profile_data = talent_profile_doc.to_dict()
                    stats = talent_profile_data.get('stats', {})
                    stats['total_earnings'] = stats.get('total_earnings', 0) + payout_per_talent
                    stats['total_shoots'] = stats.get('total_shoots', 0) + 1
                    
                    talent_profile_ref.update({
                        'stats': stats,
                        'updated_at': datetime.utcnow()
                    })
            
            # Update booking with payout info
            booking_ref.update({
                'payout_status': 'completed',
                'payout_completed_date': datetime.utcnow(),
                'payouts': payouts,
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Payouts processed for booking {booking_id}: {len(payouts)} talent")
            
            return {
                'booking_id': booking_id,
                'total_payout': talent_payout,
                'payouts': payouts
            }
            
        except ResourceNotFoundError:
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Stripe payout failed: {str(e)}")
            raise PaymentError(f"Payout failed: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to process payout: {str(e)}")
            raise
    
    @staticmethod
    async def process_refund(
        booking_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process refund for a booking.
        
        Args:
            booking_id: Booking ID.
            amount: Refund amount (None for full refund).
            reason: Refund reason.
        
        Returns:
            dict: Refund data.
        
        Raises:
            ResourceNotFoundError: If booking doesn't exist.
            PaymentError: If refund processing fails.
        """
        try:
            booking_ref = db.collection(PaymentService.BOOKINGS_COLLECTION).document(booking_id)
            booking_doc = booking_ref.get()
            
            if not booking_doc.exists:
                raise ResourceNotFoundError("Booking", booking_id)
            
            booking_data = booking_doc.to_dict()
            
            # Get payment intent IDs
            escrow_payment_id = booking_data.get('escrow_payment_id')
            final_payment_id = booking_data.get('final_payment_id')
            
            refunds = []
            
            # Refund escrow payment
            if escrow_payment_id:
                escrow_payment_ref = db.collection(PaymentService.PAYMENTS_COLLECTION).document(escrow_payment_id)
                escrow_payment_doc = escrow_payment_ref.get()
                
                if escrow_payment_doc.exists:
                    escrow_data = escrow_payment_doc.to_dict()
                    payment_intent_id = escrow_data.get('stripe_payment_intent_id')
                    
                    if payment_intent_id:
                        refund = stripe.Refund.create(
                            payment_intent=payment_intent_id,
                            amount=int(amount * 100) if amount else None,
                            reason='requested_by_customer',
                            metadata={'booking_id': booking_id, 'reason': reason}
                        )
                        
                        refunds.append({
                            'payment_id': escrow_payment_id,
                            'refund_id': refund.id,
                            'amount': refund.amount / 100
                        })
            
            # Refund final payment if exists
            if final_payment_id:
                final_payment_ref = db.collection(PaymentService.PAYMENTS_COLLECTION).document(final_payment_id)
                final_payment_doc = final_payment_ref.get()
                
                if final_payment_doc.exists:
                    final_data = final_payment_doc.to_dict()
                    payment_intent_id = final_data.get('stripe_payment_intent_id')
                    
                    if payment_intent_id:
                        refund = stripe.Refund.create(
                            payment_intent=payment_intent_id,
                            metadata={'booking_id': booking_id, 'reason': reason}
                        )
                        
                        refunds.append({
                            'payment_id': final_payment_id,
                            'refund_id': refund.id,
                            'amount': refund.amount / 100
                        })
            
            # Update booking
            booking_ref.update({
                'refund_status': 'completed',
                'refund_reason': reason,
                'refunds': refunds,
                'refunded_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Refund processed for booking {booking_id}: {len(refunds)} payments")
            
            return {
                'booking_id': booking_id,
                'refunds': refunds
            }
            
        except ResourceNotFoundError:
            raise
        except stripe.error.StripeError as e:
            logger.error(f"Stripe refund failed: {str(e)}")
            raise PaymentError(f"Refund failed: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to process refund: {str(e)}")
            raise
