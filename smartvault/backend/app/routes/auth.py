from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from ..extensions import db
from ..models import User, AuditLog
from ..security import login_required, current_user
auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.get_json() or {}
    name, email, password = data.get("name","").strip(), data.get("email","").strip().lower(), data.get("password","")
    if not name or not email or len(password) < 10:
        return jsonify(error="Name, email and password (at least 10 characters) are required"), 400
    if User.query.filter_by(email=email).first(): return jsonify(error="Email already registered"), 409
    user = User(name=name, email=email); user.set_password(password)
    db.session.add(user); db.session.commit()
    db.session.add(AuditLog(user_id=user.id, action="account.registered")); db.session.commit()
    return jsonify(user=user.public(), access_token=create_access_token(identity=str(user.id)), refresh_token=create_refresh_token(identity=str(user.id))), 201

@auth_bp.post("/login")
def login():
    data=request.get_json() or {}; email=data.get("email","").strip().lower()
    user=User.query.filter_by(email=email).first()
    if not user or not user.check_password(data.get("password","")) or not user.is_active:
        return jsonify(error="Invalid credentials or inactive account"), 401
    db.session.add(AuditLog(user_id=user.id, action="account.login")); db.session.commit()
    return jsonify(user=user.public(), access_token=create_access_token(identity=str(user.id)), refresh_token=create_refresh_token(identity=str(user.id)))

@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    return jsonify(access_token=create_access_token(identity=get_jwt_identity()))

@auth_bp.get("/me")
@login_required
def me(): return jsonify(user=current_user().public())
