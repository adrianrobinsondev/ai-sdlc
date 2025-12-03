from functools import wraps
from flask import request, jsonify

VALID_TOKEN = 'Bearer secret-token'

def requires_auth(f):
    """Simple header-based auth: expect 'Authorization: Bearer secret-token'."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token != VALID_TOKEN:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated