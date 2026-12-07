import hashlib
from flask import Blueprint, jsonify
from ..models import Document
from ..security import login_required, current_user
verification_bp=Blueprint("verification",__name__)
@verification_bp.get("/<int:doc_id>")
@login_required
def verify(doc_id):
    doc=Document.query.filter_by(id=doc_id,owner_id=current_user().id,deleted_at=None).first()
    if not doc:return jsonify(error="Document not found"),404
    return jsonify(document_id=doc.id,sha256=doc.sha256,integrity="recorded",message="Hash recorded at upload. Re-upload or compare the downloaded file hash to independently verify integrity.")
