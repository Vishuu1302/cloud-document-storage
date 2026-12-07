import hashlib, uuid, os
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from werkzeug.utils import secure_filename
from ..extensions import db
from ..models import Document, AuditLog
from ..security import login_required, current_user
from ..storage import put_file, get_file, delete_file
documents_bp=Blueprint("documents",__name__)
ALLOWED={"pdf","png","jpg","jpeg","docx","txt"}

def owned(doc_id):
    return Document.query.filter_by(id=doc_id, owner_id=current_user().id).first()

@documents_bp.get("")
@login_required
def list_docs():
    q=request.args.get("q","").strip()
    query=Document.query.filter_by(owner_id=current_user().id)
    if request.args.get("trash")=="true": query=query.filter(Document.deleted_at.isnot(None))
    else: query=query.filter(Document.deleted_at.is_(None))
    if q: query=query.filter(Document.title.ilike(f"%{q}%"))
    docs=query.order_by(Document.created_at.desc()).all()
    return jsonify(documents=[d.public() for d in docs])

@documents_bp.post("")
@login_required
def upload():
    f=request.files.get("file")
    if not f: return jsonify(error="Choose a file"),400
    original=secure_filename(f.filename or "")
    ext=original.rsplit(".",1)[-1].lower() if "." in original else ""
    if ext not in ALLOWED: return jsonify(error="Allowed formats: PDF, PNG, JPG, DOCX, TXT"),400
    data=f.read()
    if not data: return jsonify(error="Empty file"),400
    digest=hashlib.sha256(data).hexdigest(); key=f"{uuid.uuid4().hex}.{ext}"
    try: put_file(key,data,f.mimetype)
    except Exception as e: return jsonify(error=f"Storage error: {str(e)}"),500
    doc=Document(owner_id=current_user().id,title=request.form.get("title") or original,category=request.form.get("category","Other"),
                 original_name=original,stored_name=key,mime_type=f.mimetype,size_bytes=len(data),sha256=digest)
    db.session.add(doc); db.session.flush()
    db.session.add(AuditLog(user_id=current_user().id,action="document.uploaded",detail=str(doc.id))); db.session.commit()
    return jsonify(document=doc.public()),201

@documents_bp.get("/<int:doc_id>/download")
@login_required
def download(doc_id):
    doc=owned(doc_id)
    if not doc or doc.deleted_at: return jsonify(error="Document not found"),404
    return send_file(BytesIO(get_file(doc.stored_name)),as_attachment=True,download_name=doc.original_name,mimetype=doc.mime_type or "application/octet-stream")

@documents_bp.get("/<int:doc_id>/preview")
@login_required
def preview(doc_id):
    doc=owned(doc_id)
    if not doc or doc.deleted_at: return jsonify(error="Document not found"),404
    return send_file(BytesIO(get_file(doc.stored_name)),as_attachment=False,download_name=doc.original_name,mimetype=doc.mime_type or "application/octet-stream")

@documents_bp.delete("/<int:doc_id>")
@login_required
def trash(doc_id):
    doc=owned(doc_id)
    if not doc: return jsonify(error="Document not found"),404
    doc.deleted_at=datetime.now(timezone.utc); db.session.add(AuditLog(user_id=current_user().id,action="document.trashed",detail=str(doc.id))); db.session.commit()
    return jsonify(message="Moved to trash")

@documents_bp.post("/<int:doc_id>/restore")
@login_required
def restore(doc_id):
    doc=owned(doc_id)
    if not doc: return jsonify(error="Document not found"),404
    doc.deleted_at=None; db.session.commit(); return jsonify(message="Restored")

@documents_bp.delete("/<int:doc_id>/permanent")
@login_required
def permanent_delete(doc_id):
    doc=owned(doc_id)
    if not doc or not doc.deleted_at: return jsonify(error="Move document to trash first"),404
    delete_file(doc.stored_name); db.session.delete(doc); db.session.commit(); return jsonify(message="Permanently deleted")
