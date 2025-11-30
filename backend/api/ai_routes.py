from flask import Blueprint, request, jsonify
from backend.services.ai_service import ai_service
from backend.middleware.auth_middleware import require_auth
import logging

ai_bp = Blueprint('ai', __name__, url_prefix='/api/v1/ai')
logger = logging.getLogger(__name__)

@ai_bp.route('/analyze', methods=['POST'])
# @require_auth # Temporarily disabled for easier testing/demo
def analyze_image():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400

        # Read file data
        image_data = file.read()
        mime_type = file.content_type or "image/jpeg"

        # Analyze
        result = ai_service.analyze_portfolio_image(image_data, mime_type)
        
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error in analyze_image: {e}")
        return jsonify({'error': str(e)}), 500
