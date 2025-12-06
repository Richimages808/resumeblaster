"""
Main Flask application.
Initializes the app and registers all routes.
"""

from flask import Flask
from flask_cors import CORS
import logging
import os

print("DEBUG: STARTING BACKEND MAIN.PY")

from backend.config import config
from backend.core.firebase_admin import firebase_admin_instance
from backend.middleware.auth_middleware import register_auth_middleware

# Import blueprints
from backend.api.auth_routes import auth_bp
from backend.api.user_routes import users_bp
from backend.api.talent_routes import talent_bp
from backend.api.client_routes import clients_bp
from backend.api.booking_routes import bookings_bp
from backend.api.search_routes import search_bp
from backend.api.admin_routes import admin_bp
from backend.api.ai_routes import ai_bp
from backend.api.notification_routes import notification_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO if config.ENVIRONMENT == 'production' else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def create_app():
    """Create and configure Flask application."""
    
    app = Flask(__name__)
    
    # Load configuration
    app.config['SECRET_KEY'] = config.SECRET_KEY
    app.config['ENV'] = config.ENVIRONMENT
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Firebase Admin SDK is initialized on import
    logger.info("Firebase Admin SDK initialized")
    
    # Register middleware
    register_auth_middleware(app)
    logger.info("Middleware registered")
    
    # Register blueprints
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(talent_bp)
    app.register_blueprint(clients_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(notification_bp)
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    @app.route('/api/', methods=['GET'])
    def root():
        return {
            'message': 'Talent Booking SaaS API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/v1/auth',
                'users': '/api/v1/users',
                'talent': '/api/v1/talent',
                'clients': '/api/v1/clients',
                'bookings': '/api/v1/bookings',
                'search': '/api/v1/search',
                'admin': '/api/v1/admin'
            }
        }, 200
    
    return app


if __name__ == '__main__':
    app = create_app()
    
    # Run the application
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"Starting Flask application on port {port}")
    logger.info(f"Environment: {config.ENVIRONMENT}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=config.ENVIRONMENT != 'production'
    )
