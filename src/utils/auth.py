from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, jsonify, request, g

from src.models.Users import Users, UserStatusE, RoleE

def generate_token(user, expires_in_hours=2):
    """Generate a JWT token for the given user.
    """
    payload = {
        'user_id': user.id,
        'exp': datetime.now(timezone.utc) + timedelta(hours=expires_in_hours),
        'Name': user.Name,
        'role': user.Role,
        'iat': datetime.now(timezone.utc),
    }
    token = jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    return token

def token_required(f):
    """Decorator to protect routes that require authentication.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        #Codigo que genero la IA linea 30 a la 34
        auth_header = request.headers.get('Authorization','')
        parts = auth_header.split()

        if len (parts) ==2 and parts[0] == 'Bearer':
            token = parts[1]

        if not token:
            return jsonify({'success': False, 'message': 'Token is missing!'}), 401

        try:
            payload = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token!'}), 401

        current_user = Users.get_by_id(payload['user_id'])
        if not current_user:
            return jsonify({'success': False, 'message': 'User not found!'}), 401

        if current_user.UserStatus != UserStatusE.ACTIVE:
            return jsonify({'success': False, 'message': 'User is not active!'}), 401
        
        g.current_user = current_user
        return f(*args, **kwargs)

    return decorated

def role_required(*roles):

    allowed_roles = [role.value if isinstance(role, RoleE) else role for role in roles]

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            current_user = getattr (g, 'current_user', None)
            if current_user is None:
                return jsonify ({'success': False,
                                  'message': 'role_required must be placed below token_required'}), 500

            if current_user.Role not in allowed_roles:
                return jsonify({'success': False,
                                 'message': 'You do not have permission to perform this action'}), 403

            return f(*args, **kwargs)
            
        return decorated

    return decorator
