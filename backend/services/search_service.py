"""
Search service for talent discovery.
Provides filtering and search capabilities for finding talent.
"""

from typing import Optional, List, Dict, Any
import logging

from backend.core.firebase_admin import db
from backend.core.permissions import UserRole, UserStatus

logger = logging.getLogger(__name__)


class SearchService:
    """Service for searching and filtering talent."""
    
    USERS_COLLECTION = 'users'
    
    @staticmethod
    def search_talent(
        categories: Optional[List[str]] = None,
        location_city: Optional[str] = None,
        location_state: Optional[str] = None,
        min_rating: Optional[float] = None,
        max_rate: Optional[float] = None,
        availability_date: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Search for talent with filters.
        
        Note: This is a basic implementation. For production, use:
        - Algolia for full-text search
        - Elasticsearch for complex queries
        - Firebase Extensions for search
        
        Args:
            categories: Filter by talent categories.
            location_city: Filter by city.
            location_state: Filter by state.
            min_rating: Minimum rating.
            max_rate: Maximum daily rate.
            availability_date: Filter by availability date.
            limit: Results per page.
            offset: Pagination offset.
        
        Returns:
            dict: {results: [...], total: int, limit: int, offset: int}
        """
        try:
            # Get all approved talent
            query = db.collection(SearchService.USERS_COLLECTION)\
                     .where('role', '==', UserRole.TALENT.value)\
                     .where('status', '==', UserStatus.APPROVED.value)
            
            all_results = []
            
            for user_doc in query.stream():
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
                
                if location_city:
                    if talent_data.get('location', {}).get('city', '').lower() != location_city.lower():
                        continue
                
                if location_state:
                    if talent_data.get('location', {}).get('state', '').lower() != location_state.lower():
                        continue
                
                if min_rating:
                    if talent_data.get('stats', {}).get('rating', 0) < min_rating:
                        continue
                
                if max_rate:
                    daily_rate = talent_data.get('rates', {}).get('daily', float('inf'))
                    if daily_rate > max_rate:
                        continue
                
                if availability_date:
                    if availability_date not in talent_data.get('availability', []):
                        continue
                
                # Combine data
                result = {
                    'user_id': uid,
                    'name': f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}",
                    'email': user_data.get('email'),
                    'profile_image_url': user_data.get('profile_image_url'),
                    'bio': talent_data.get('bio'),
                    'categories': talent_data.get('categories', []),
                    'location': talent_data.get('location', {}),
                    'rates': talent_data.get('rates', {}),
                    'stats': talent_data.get('stats', {}),
                    'portfolio_id': talent_data.get('portfolio_id')
                }
                
                all_results.append(result)
            
            # Apply pagination
            total = len(all_results)
            paginated_results = all_results[offset:offset + limit]
            
            logger.info(f"Search returned {len(paginated_results)} of {total} results")
            
            return {
                'results': paginated_results,
                'total': total,
                'limit': limit,
                'offset': offset
            }
            
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            raise
