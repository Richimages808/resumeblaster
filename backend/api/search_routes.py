"""
Search API routes.
"""

from flask import Blueprint, request, jsonify

from backend.services.search_service import SearchService

search_bp = Blueprint('search', __name__, url_prefix='/api/v1/search')


@search_bp.route('/talent', methods=['GET'])
def search_talent():
    """
    Search for talent.
    
    Query Parameters:
        - categories: Comma-separated list of categories
        - location_city: City filter
        - location_state: State filter
        - min_rating: Minimum rating
        - max_rate: Maximum daily rate
        - availability_date: Date in YYYY-MM-DD format
        - limit: Results per page (default: 20)
        - offset: Pagination offset (default: 0)
    """
    try:
        categories = request.args.get('categories')
        if categories:
            categories = categories.split(',')
        
        location_city = request.args.get('location_city')
        location_state = request.args.get('location_state')
        min_rating = request.args.get('min_rating', type=float)
        max_rate = request.args.get('max_rate', type=float)
        availability_date = request.args.get('availability_date')
        limit = request.args.get('limit', 20, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        shoot_type = request.args.get('shoot_type')
        budget = request.args.get('budget', type=float)
        
        results = SearchService.search_talent(
            categories=categories,
            location_city=location_city,
            location_state=location_state,
            min_rating=min_rating,
            max_rate=max_rate,
            availability_date=availability_date,
            shoot_type=shoot_type,
            budget=budget,
            limit=limit,
            offset=offset
        )
        
        return jsonify(results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
