"""
Notification API routes.
Handles sending notifications.
"""

from flask import Blueprint, request, jsonify
from backend.services.notification_service import NotificationService

notification_bp = Blueprint('notifications', __name__, url_prefix='/api/v1/notifications')

@notification_bp.route('/application-received', methods=['POST'])
def send_application_received():
    """
    Send application received email.
    
    Request Body:
        {
            "email": "user@example.com",
            "name": "User Name"
        }
    """
    try:
        data = request.get_json()
        email = data.get('email')
        name = data.get('name')
        
        if not email or not name:
            return jsonify({'error': 'Email and name are required'}), 400
            
        success = NotificationService.send_application_received_notification(email, name)
        
        if success:
            return jsonify({'message': 'Notification sent successfully'}), 200
        else:
            return jsonify({'error': 'Failed to send notification'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
