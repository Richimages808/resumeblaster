"""
Talent service for managing talent profiles and portfolios.
Handles talent onboarding, profile management, and portfolio operations.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

from backend.core.firebase_admin import db, bucket
from backend.core.permissions import UserRole, UserStatus, set_user_role
from backend.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    AuthorizationError,
    ConflictError
)
from backend.models.user import (
    TalentProfileCreate,
    TalentProfileUpdate,
    TalentApplicationRequest
)

logger = logging.getLogger(__name__)


class TalentService:
    """Service for talent management operations."""
    
    USERS_COLLECTION = 'users'
    PORTFOLIOS_COLLECTION = 'portfolios'
    
    @staticmethod
    async def apply_as_talent(uid: str, application: TalentApplicationRequest) -> Dict[str, Any]:
        """
        Submit application to become talent.
        
        Args:
            uid: User's Firebase UID.
            application: Talent application data.
        
        Returns:
            dict: Created talent profile.
        
        Raises:
            ResourceNotFoundError: If user doesn't exist.
            ConflictError: If user already has talent profile.
        """
        try:
            user_ref = db.collection(TalentService.USERS_COLLECTION).document(uid)
            user_doc = user_ref.get()
            
            if not user_doc.exists:
                raise ResourceNotFoundError("User", uid)
            
            user_data = user_doc.to_dict()
            
            # Check if user already has talent profile
            talent_profile_ref = user_ref.collection('talentProfile').document('profile')
            if talent_profile_ref.get().exists:
                raise ConflictError("User already has a talent profile")
            
            # Create talent profile
            talent_profile_dict = {
                'bio': application.talent_profile.bio,
                'categories': application.talent_profile.categories,
                'location': application.talent_profile.location.dict(),
                'rates': application.talent_profile.rates.dict(),
                'availability': application.talent_profile.availability or [],
                'portfolio_id': None,
                'stats': {
                    'total_shoots': 0,
                    'total_earnings': 0,
                    'rating': 0.0
                },
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            talent_profile_ref.set(talent_profile_dict)
            
            # Update user status to pending (awaiting admin approval)
            user_ref.update({
                'status': UserStatus.PENDING.value,
                'updated_at': datetime.utcnow()
            })
            
            # Create portfolio if items provided
            if application.portfolio_items:
                portfolio_id = await TalentService._create_portfolio(
                    uid, 
                    application.talent_profile.categories[0],
                    application.portfolio_items
                )
                talent_profile_ref.update({'portfolio_id': portfolio_id})
                talent_profile_dict['portfolio_id'] = portfolio_id
            
            logger.info(f"Talent application submitted for user {uid}")
            
            return talent_profile_dict
            
        except (ResourceNotFoundError, ConflictError):
            raise
        except Exception as e:
            logger.error(f"Failed to submit talent application for {uid}: {str(e)}")
            raise
    
    @staticmethod
    def get_talent_profile(uid: str) -> Dict[str, Any]:
        """
        Get talent profile by user UID.
        
        Args:
            uid: User's Firebase UID.
        
        Returns:
            dict: Talent profile data.
        
        Raises:
            ResourceNotFoundError: If talent profile doesn't exist.
        """
        try:
            talent_profile_ref = (
                db.collection(TalentService.USERS_COLLECTION)
                .document(uid)
                .collection('talentProfile')
                .document('profile')
            )
            
            talent_doc = talent_profile_ref.get()
            
            if not talent_doc.exists:
                raise ResourceNotFoundError("Talent profile", uid)
            
            return talent_doc.to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get talent profile for {uid}: {str(e)}")
            raise
    
    @staticmethod
    def update_talent_profile(uid: str, profile_data: TalentProfileUpdate) -> Dict[str, Any]:
        """
        Update talent profile.
        
        Args:
            uid: User's Firebase UID.
            profile_data: Updated profile data.
        
        Returns:
            dict: Updated talent profile.
        
        Raises:
            ResourceNotFoundError: If talent profile doesn't exist.
        """
        try:
            talent_profile_ref = (
                db.collection(TalentService.USERS_COLLECTION)
                .document(uid)
                .collection('talentProfile')
                .document('profile')
            )
            
            talent_doc = talent_profile_ref.get()
            
            if not talent_doc.exists:
                raise ResourceNotFoundError("Talent profile", uid)
            
            # Build update dict
            update_dict = {}
            
            if profile_data.bio is not None:
                update_dict['bio'] = profile_data.bio
            if profile_data.categories is not None:
                update_dict['categories'] = profile_data.categories
            if profile_data.location is not None:
                update_dict['location'] = profile_data.location.dict()
            if profile_data.rates is not None:
                update_dict['rates'] = profile_data.rates.dict()
            if profile_data.availability is not None:
                update_dict['availability'] = profile_data.availability
            
            update_dict['updated_at'] = datetime.utcnow()
            
            talent_profile_ref.update(update_dict)
            
            logger.info(f"Talent profile updated for user {uid}")
            
            return talent_profile_ref.get().to_dict()
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to update talent profile for {uid}: {str(e)}")
            raise
    
    @staticmethod
    async def _create_portfolio(
        uid: str, 
        primary_category: str,
        initial_items: List[Dict[str, Any]] = None
    ) -> str:
        """
        Create a portfolio for talent.
        
        Args:
            uid: User's Firebase UID.
            primary_category: Primary talent category.
            initial_items: Initial portfolio items.
        
        Returns:
            str: Portfolio ID.
        """
        try:
            # Create portfolio document
            portfolio_ref = db.collection(TalentService.PORTFOLIOS_COLLECTION).document()
            portfolio_id = portfolio_ref.id
            
            portfolio_dict = {
                'portfolio_id': portfolio_id,
                'user_id': uid,
                'title': f"{primary_category.replace('_', ' ').title()} Portfolio",
                'categories': [primary_category],
                'cover_image_url': None,
                'item_count': len(initial_items) if initial_items else 0,
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            portfolio_ref.set(portfolio_dict)
            
            # Add initial items if provided
            if initial_items:
                for item in initial_items:
                    await TalentService.add_portfolio_item(portfolio_id, item)
            
            logger.info(f"Portfolio created: {portfolio_id} for user {uid}")
            
            return portfolio_id
            
        except Exception as e:
            logger.error(f"Failed to create portfolio for {uid}: {str(e)}")
            raise
    
    @staticmethod
    async def add_portfolio_item(portfolio_id: str, item_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add item to portfolio.
        
        Args:
            portfolio_id: Portfolio ID.
            item_data: Portfolio item data (image_url, title, description, etc.).
        
        Returns:
            dict: Created portfolio item.
        
        Raises:
            ResourceNotFoundError: If portfolio doesn't exist.
        """
        try:
            portfolio_ref = db.collection(TalentService.PORTFOLIOS_COLLECTION).document(portfolio_id)
            portfolio_doc = portfolio_ref.get()
            
            if not portfolio_doc.exists:
                raise ResourceNotFoundError("Portfolio", portfolio_id)
            
            # Create portfolio item
            item_ref = portfolio_ref.collection('items').document()
            item_id = item_ref.id
            
            item_dict = {
                'item_id': item_id,
                'image_url': item_data.get('image_url'),
                'thumbnail_url': item_data.get('thumbnail_url'),
                'title': item_data.get('title', 'Untitled'),
                'description': item_data.get('description', ''),
                'category': item_data.get('category', ''),
                'tags': item_data.get('tags', []),
                'uploaded_at': datetime.utcnow()
            }
            
            item_ref.set(item_dict)
            
            # Update portfolio item count
            portfolio_data = portfolio_doc.to_dict()
            new_count = portfolio_data.get('item_count', 0) + 1
            
            portfolio_ref.update({
                'item_count': new_count,
                'updated_at': datetime.utcnow()
            })
            
            # Set as cover image if first item
            if new_count == 1 and item_data.get('image_url'):
                portfolio_ref.update({'cover_image_url': item_data['image_url']})
            
            logger.info(f"Portfolio item added: {item_id} to portfolio {portfolio_id}")
            
            return item_dict
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to add portfolio item to {portfolio_id}: {str(e)}")
            raise
    
    @staticmethod
    def get_portfolio(portfolio_id: str) -> Dict[str, Any]:
        """
        Get portfolio with all items.
        
        Args:
            portfolio_id: Portfolio ID.
        
        Returns:
            dict: Portfolio data with items.
        
        Raises:
            ResourceNotFoundError: If portfolio doesn't exist.
        """
        try:
            portfolio_ref = db.collection(TalentService.PORTFOLIOS_COLLECTION).document(portfolio_id)
            portfolio_doc = portfolio_ref.get()
            
            if not portfolio_doc.exists:
                raise ResourceNotFoundError("Portfolio", portfolio_id)
            
            portfolio_data = portfolio_doc.to_dict()
            
            # Get portfolio items
            items_ref = portfolio_ref.collection('items')
            items = [item.to_dict() for item in items_ref.stream()]
            
            portfolio_data['items'] = items
            
            return portfolio_data
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get portfolio {portfolio_id}: {str(e)}")
            raise
    
    @staticmethod
    def delete_portfolio_item(portfolio_id: str, item_id: str) -> None:
        """
        Delete portfolio item.
        
        Args:
            portfolio_id: Portfolio ID.
            item_id: Item ID to delete.
        
        Raises:
            ResourceNotFoundError: If portfolio or item doesn't exist.
        """
        try:
            portfolio_ref = db.collection(TalentService.PORTFOLIOS_COLLECTION).document(portfolio_id)
            portfolio_doc = portfolio_ref.get()
            
            if not portfolio_doc.exists:
                raise ResourceNotFoundError("Portfolio", portfolio_id)
            
            item_ref = portfolio_ref.collection('items').document(item_id)
            item_doc = item_ref.get()
            
            if not item_doc.exists:
                raise ResourceNotFoundError("Portfolio item", item_id)
            
            # Delete item
            item_ref.delete()
            
            # Update portfolio item count
            portfolio_data = portfolio_doc.to_dict()
            new_count = max(0, portfolio_data.get('item_count', 1) - 1)
            
            portfolio_ref.update({
                'item_count': new_count,
                'updated_at': datetime.utcnow()
            })
            
            logger.info(f"Portfolio item deleted: {item_id} from portfolio {portfolio_id}")
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to delete portfolio item {item_id}: {str(e)}")
            raise
    
    @staticmethod
    def search_talent(
        categories: Optional[List[str]] = None,
        location: Optional[str] = None,
        min_rating: Optional[float] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search for talent based on filters.
        
        Args:
            categories: Filter by talent categories.
            location: Filter by location (city or state).
            min_rating: Minimum rating filter.
            limit: Maximum results to return.
        
        Returns:
            list: List of matching talent profiles.
        """
        try:
            # This is a simplified search - in production, use Algolia or similar
            users_ref = db.collection(TalentService.USERS_COLLECTION)
            
            # Get all approved talent
            users_query = users_ref.where('role', '==', UserRole.TALENT.value)\
                                   .where('status', '==', UserStatus.APPROVED.value)\
                                   .limit(limit)
            
            results = []
            
            for user_doc in users_query.stream():
                user_data = user_doc.to_dict()
                uid = user_data['uid']
                
                # Get talent profile
                talent_profile_ref = user_doc.reference.collection('talentProfile').document('profile')
                talent_doc = talent_profile_ref.get()
                
                if not talent_doc.exists:
                    continue
                
                talent_data = talent_doc.to_dict()
                
                # Apply filters
                if categories:
                    if not any(cat in talent_data.get('categories', []) for cat in categories):
                        continue
                
                if location:
                    talent_location = talent_data.get('location', {})
                    if location.lower() not in [
                        talent_location.get('city', '').lower(),
                        talent_location.get('state', '').lower()
                    ]:
                        continue
                
                if min_rating:
                    if talent_data.get('stats', {}).get('rating', 0) < min_rating:
                        continue
                
                # Combine user and talent data
                result = {
                    **user_data,
                    'talent_profile': talent_data
                }
                
                results.append(result)
            
            logger.info(f"Talent search returned {len(results)} results")
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to search talent: {str(e)}")
            raise
