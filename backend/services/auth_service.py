import jwt
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from flask import current_app

def hash_password(password):
    return generate_password_hash(password)

def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)

def generate_jwt_token(admin_id, username):
    secret = current_app.config.get('JWT_SECRET_KEY', 'slicestation-jwt-secret-key-2026')
    payload = {
        'admin_id': admin_id,
        'username': username,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, secret, algorithm='HS256')

def decode_jwt_token(token):
    secret = current_app.config.get('JWT_SECRET_KEY', 'slicestation-jwt-secret-key-2026')
    try:
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None
