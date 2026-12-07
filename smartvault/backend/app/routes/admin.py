from flask import Blueprint, jsonify
from sqlalchemy import func
from ..extensions import db
from ..models import User, Document, AuditLog
from ..security import admin_required
admin_bp=Blueprint("admin",__name__)
@admin_bp.get("/overview")
@admin_required
def overview():
    return jsonify(users=User.query.count(),documents=Document.query.filter_by(deleted_at=None).count(),
                   storage_bytes=db.session.query(func.coalesce(func.sum(Document.size_bytes),0)).filter_by(deleted_at=None).scalar(),
                   recent=[{"action":a.action,"detail":a.detail,"created_at":a.created_at.isoformat()} for a in AuditLog.query.order_by(AuditLog.created_at.desc()).limit(20)])
@admin_bp.get("/users")
@admin_required
def users(): return jsonify(users=[u.public() for u in User.query.order_by(User.created_at.desc()).all()])
