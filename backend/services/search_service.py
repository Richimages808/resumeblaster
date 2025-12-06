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
        shoot_type: Optional[str] = None, # New
        budget: Optional[float] = None, # New
        limit: int = 20,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Search for talent with filters and AI matching.
        """
        try:
            # Get all approved talent
            query = db.collection(SearchService.USERS_COLLECTION)\
                     .where('role', '==', UserRole.TALENT.value)\
                     .where('status', '==', UserStatus.APPROVED.value)
            
            all_results = []
            
            for user_doc in query.stream():
                user_data = user_doc.to_dict()
                uid = user_data.get('uid', user_doc.id)
                
                # Get talent profile
                talent_profile_ref = user_doc.reference.collection('talentProfile').document('profile')
                talent_doc = talent_profile_ref.get()
                
                if not talent_doc.exists:
                    continue
                
                talent_data = talent_doc.to_dict()
                
                # --- Filtering ---
                
                # Category Filter (Strict)
                if categories:
                    if not any(cat in talent_data.get('categories', []) for cat in categories):
                        continue
                
                # Availability Filter (Strict)
                if availability_date:
                    if availability_date not in talent_data.get('availability', []):
                        continue

                # --- Scoring (AI Matching) ---
                match_score = 0
                match_reasons = []
                
                # 1. Location Match (+30)
                if location_city and talent_data.get('location', {}).get('city', '').lower() == location_city.lower():
                    match_score += 30
                    match_reasons.append("Location Match")
                elif location_state and talent_data.get('location', {}).get('state', '').lower() == location_state.lower():
                    match_score += 15 # Partial match
                    match_reasons.append("State Match")

                # 2. Category/Shoot Type Match (+30)
                # If shoot_type is provided, check if it matches categories or traits
                if shoot_type:
                    if shoot_type in talent_data.get('categories', []):
                        match_score += 30
                        match_reasons.append(f"Perfect for {shoot_type}")
                    elif any(shoot_type.lower() in trait.lower() for trait in talent_data.get('traits', [])):
                        match_score += 20
                        match_reasons.append(f"Good for {shoot_type}")

                # 3. Budget Match (+20)
                if budget:
                    daily_rate = talent_data.get('rates', {}).get('daily', float('inf'))
                    if daily_rate <= budget:
                        match_score += 20
                        match_reasons.append("Within Budget")
                    elif daily_rate <= budget * 1.2: # Slightly over budget
                        match_score += 10
                
                # 4. Rating Boost (+10)
                if talent_data.get('stats', {}).get('rating', 0) >= 4.8:
                    match_score += 10
                    match_reasons.append("Top Rated")

                # 5. Base Score for just showing up (if no specific filters, everyone gets something)
                match_score += 10 

                # Normalize Score (Cap at 100)
                match_score = min(match_score, 100)

                # Filter by strict constraints if provided, otherwise use score to sort
                if min_rating and talent_data.get('stats', {}).get('rating', 0) < min_rating:
                    continue
                
                if max_rate:
                     daily_rate = talent_data.get('rates', {}).get('daily', float('inf'))
                     if daily_rate > max_rate:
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
                    'portfolio_id': talent_data.get('portfolio_id'),
                    'portfolio': talent_data.get('portfolio', []), # Add portfolio array
                    'match_score': match_score,
                    'match_reasons': match_reasons
                }
                print(f"DEBUG: Processing {result['name']}, Portfolio count: {len(result['portfolio'])}")
                
                all_results.append(result)
            
            # Sort by Match Score (Descending)
            all_results.sort(key=lambda x: x['match_score'], reverse=True)
            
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
