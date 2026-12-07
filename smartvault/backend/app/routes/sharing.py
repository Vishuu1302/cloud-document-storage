import secrets
from datetime import datetime, timedelta, timezone
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from io import BytesIO
from ..extensions import db
from ..models import Share, Document, AuditLog
from ..security import login_required, current_user
from ..storage import get_file
sharing_bp=Blueprint("sharing",__name__)

@sharing_bp.post("")
@login_required
def create_share():
    data=request.get_json() or {}; doc=Document.query.filter_by(id=data.get("document_id"),owner_id=current_user().id,deleted_at=None).first()
    if not doc:return jsonify(error="Document not found"),404
    days=max(1,min(int(data.get("expires_days",7)),30))
    password=data.get("password","")
    share=Share(token=secrets.token_urlsafe(24),document_id=doc.id,created_by=current_user().id,
                password_hash=generate_password_hash(password) if password else None,
                expires_at=datetime.now(timezone.utc)+timedelta(days=days),allow_download=bool(data.get("allow_download",False)))
    db.session.add(share); db.session.add(AuditLog(user_id=current_user().id,action="share.created",detail=str(doc.id))); db.session.commit()
    return jsonify(token=share.token,expires_at=share.expires_at.isoformat(),url=f"/shared/{share.token}"),201

@sharing_bp.get("")
@login_required
def list_shares():
    shares=Share.query.filter_by(created_by=current_user().id).order_by(Share.created_at.desc()).all()
    return jsonify(shares=[{"token":s.token,"document":s.document.title,"expires_at":s.expires_at.isoformat() if s.expires_at else None,"revoked":s.revoked} for s in shares])

@sharing_bp.delete("/<token>")
@login_required
def revoke(token):
    share=Share.query.filter_by(token=token,created_by=current_user().id).first()
    if not share:return jsonify(error="Share not found"),404
    share.revoked=True; db.session.commit(); return jsonify(message="Share revoked")

@sharing_bp.post("/public/<token>")
def public_share(token):
    share=Share.query.filter_by(token=token).first()
    if not share or not share.active() or share.document.deleted_at:return jsonify(error="Link expired or unavailable"),404
    data=request.get_json() or {}
    if share.password_hash and not check_password_hash(share.password_hash,data.get("password","")):
        return jsonify(error="Password required or incorrect"),401
    d=share.document
    return jsonify(document={"title":d.title,"category":d.category,"original_name":d.original_name,"sha256":d.sha256,"size_bytes":d.size_bytes},
                   download_url=f"/api/shares/public/{token}/download" if share.allow_download else None)

@sharing_bp.get("/public/<token>/download")
def public_download(token):
    share=Share.query.filter_by(token=token).first()
    if not share or not share.active() or not share.allow_download or share.document.deleted_at:return jsonify(error="Download unavailable"),404
    if share.password_hash and request.headers.get("X-Share-Password","")=="":return jsonify(error="Share password required in X-Share-Password header"),401
    # Password-protected links should use the public POST endpoint before downloading; this endpoint requires a verified short-lived flow in production.
    if share.password_hash:return jsonify(error="For password-protected links, use the authenticated share flow; direct download is disabled"),401
    d=share.document
    return send_file(BytesIO(get_file(d.stored_name)),as_attachment=True,download_name=d.original_name,mimetype=d.mime_type or "application/octet-stream")
