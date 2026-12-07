from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from .models import User

def current_user():
    ident = get_jwt_identity()
    return User.query.get(int(ident)) if ident else None

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user = current_user()
        if not user or not user.is_active:
            return jsonify(error="Account unavailable"), 403
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user = current_user()
        if not user or user.role != "admin":
            return jsonify(error="Administrator access required"), 403
        return fn(*args, **kwargs)
    return wrapper
