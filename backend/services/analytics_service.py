"""
Analytics service for dashboard metrics and reporting.
Provides metrics for users, talent, clients, and admins.
"""

from typing import Dict, Any
from datetime import datetime, timedelta
import logging

from backend.core.firebase_admin import db
from backend.core.exceptions import ResourceNotFoundError

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for analytics and metrics."""
    
    USERS_COLLECTION = 'users'
    BOOKINGS_COLLECTION = 'bookings'
    PAYMENTS_COLLECTION = 'payments'
    DISPUTES_COLLECTION = 'disputes'
    
    @staticmethod
    def get_talent_analytics(talent_id: str) -> Dict[str, Any]:
        """
        Get analytics for talent dashboard.
        
        Args:
            talent_id: Talent's user ID.
        
        Returns:
            dict: Talent analytics data.
        """
        try:
            # Get talent profile
            talent_ref = db.collection(AnalyticsService.USERS_COLLECTION).document(talent_id)
            talent_profile_ref = talent_ref.collection('talentProfile').document('profile')
            talent_doc = talent_profile_ref.get()
            
            if not talent_doc.exists:
                raise ResourceNotFoundError("Talent profile", talent_id)
            
            talent_data = talent_doc.to_dict()
            stats = talent_data.get('stats', {})
            
            # Get bookings
            bookings_ref = talent_ref.collection('bookings')
            all_bookings = list(bookings_ref.stream())
            
            # Calculate this month's stats
            this_month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            this_month_shoots = 0
            this_month_earnings = 0
            
            for booking_ref in all_bookings:
                booking_id = booking_ref.to_dict()['booking_id']
                booking_doc = db.collection(AnalyticsService.BOOKINGS_COLLECTION).document(booking_id).get()
                
                if booking_doc.exists:
                    booking_data = booking_doc.to_dict()
                    created_at = booking_data.get('created_at')
                    
                    if created_at and created_at >= this_month_start:
                        if booking_data.get('status') == 'completed':
                            this_month_shoots += 1
                            # Estimate earnings (would be calculated from actual payouts)
                            budget = booking_data.get('budget', {})
                            talent_count = len(booking_data.get('talent_ids', []))
                            this_month_earnings += budget.get('talent_payout', 0) / talent_count
            
            return {
                'total_shoots': stats.get('total_shoots', 0),
                'total_earnings': stats.get('total_earnings', 0),
                'average_rating': stats.get('rating', 0.0),
                'this_month': {
                    'shoots': this_month_shoots,
                    'earnings': round(this_month_earnings, 2)
                },
                'upcoming_bookings': len([b for b in all_bookings]),
                'pending_payments': 0  # Would calculate from payment records
            }
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get talent analytics for {talent_id}: {str(e)}")
            raise
    
    @staticmethod
    def get_client_analytics(client_id: str) -> Dict[str, Any]:
        """
        Get analytics for client dashboard.
        
        Args:
            client_id: Client's user ID.
        
        Returns:
            dict: Client analytics data.
        """
        try:
            # Get client profile
            client_ref = db.collection(AnalyticsService.USERS_COLLECTION).document(client_id)
            client_profile_ref = client_ref.collection('clientProfile').document('profile')
            client_doc = client_profile_ref.get()
            
            if not client_doc.exists:
                raise ResourceNotFoundError("Client profile", client_id)
            
            client_data = client_doc.to_dict()
            stats = client_data.get('stats', {})
            
            # Get bookings
            bookings_ref = client_ref.collection('bookings')
            all_bookings = list(bookings_ref.stream())
            
            # Calculate this month's stats
            this_month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            this_month_bookings = 0
            this_month_spent = 0
            
            for booking_ref in all_bookings:
                booking_id = booking_ref.to_dict()['booking_id']
                booking_doc = db.collection(AnalyticsService.BOOKINGS_COLLECTION).document(booking_id).get()
                
                if booking_doc.exists:
                    booking_data = booking_doc.to_dict()
                    created_at = booking_data.get('created_at')
                    
                    if created_at and created_at >= this_month_start:
                        this_month_bookings += 1
                        if booking_data.get('status') in ['completed', 'in_progress']:
                            this_month_spent += booking_data.get('budget', {}).get('total', 0)
            
            return {
                'total_bookings': stats.get('total_bookings', 0),
                'total_spent': stats.get('total_spent', 0),
                'average_rating': stats.get('rating', 0.0),
                'this_month': {
                    'bookings': this_month_bookings,
                    'spent': round(this_month_spent, 2)
                },
                'upcoming_shoots': len([b for b in all_bookings])
            }
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get client analytics for {client_id}: {str(e)}")
            raise
    
    @staticmethod
    def get_admin_analytics() -> Dict[str, Any]:
        """
        Get system-wide analytics for admin dashboard.
        
        Returns:
            dict: Admin analytics data.
        """
        try:
            # Count users
            users_ref = db.collection(AnalyticsService.USERS_COLLECTION)
            all_users = list(users_ref.stream())
            
            total_users = len(all_users)
            active_users = sum(1 for u in all_users if u.to_dict().get('status') == 'approved')
            
            # Count new users this month
            this_month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            new_users_this_month = sum(
                1 for u in all_users
                if u.to_dict().get('created_at', datetime.min) >= this_month_start
            )
            
            # Count bookings
            bookings_ref = db.collection(AnalyticsService.BOOKINGS_COLLECTION)
            all_bookings = list(bookings_ref.stream())
            
            total_bookings = len(all_bookings)
            completed_bookings = sum(1 for b in all_bookings if b.to_dict().get('status') == 'completed')
            active_bookings = sum(1 for b in all_bookings if b.to_dict().get('status') in ['pending', 'confirmed', 'in_progress'])
            
            # Calculate revenue
            total_revenue = 0
            monthly_revenue = 0
            
            for booking_doc in all_bookings:
                booking_data = booking_doc.to_dict()
                if booking_data.get('status') == 'completed':
                    platform_fee = booking_data.get('budget', {}).get('platform_fee', 0)
                    total_revenue += platform_fee
                    
                    created_at = booking_data.get('created_at')
                    if created_at and created_at >= this_month_start:
                        monthly_revenue += platform_fee
            
            # Count disputes
            disputes_ref = db.collection(AnalyticsService.DISPUTES_COLLECTION)
            active_disputes = sum(
                1 for d in disputes_ref.where('status', '==', 'open').stream()
            )
            
            # Count pending approvals
            pending_approvals = sum(
                1 for u in all_users
                if u.to_dict().get('status') == 'pending'
            )
            
            return {
                'total_users': total_users,
                'active_users': active_users,
                'new_users_this_month': new_users_this_month,
                'total_bookings': total_bookings,
                'completed_bookings': completed_bookings,
                'active_bookings': active_bookings,
                'monthly_revenue': round(monthly_revenue, 2),
                'total_revenue': round(total_revenue, 2),
                'pending_approvals': pending_approvals,
                'active_disputes': active_disputes,
                'platform_fee_percentage': 15
            }
            
        except Exception as e:
            logger.error(f"Failed to get admin analytics: {str(e)}")
            raise
