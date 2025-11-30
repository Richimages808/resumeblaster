import sys
import os

# Add current directory to path so we can import backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from firebase_functions import https_fn
from backend.main import create_app

# Create the Flask app
app = create_app()

# Expose the Flask app as a Cloud Function
@https_fn.on_request(max_instances=10)
def api(req: https_fn.Request) -> https_fn.Response:
    with app.request_context(req.environ):
        return app.full_dispatch_request()
