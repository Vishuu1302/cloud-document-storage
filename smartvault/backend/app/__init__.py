from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from .extensions import db
from .config import Config
from .models import User, Document, Share, AuditLog
from .routes.auth import auth_bp
from .routes.documents import documents_bp
from .routes.sharing import sharing_bp
from .routes.admin import admin_bp
from .routes.verification import verification_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, origins=app.config["CORS_ORIGINS"])
    db.init_app(app)
    JWTManager(app)
    Migrate(app, db)
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(documents_bp, url_prefix="/api/documents")
    app.register_blueprint(sharing_bp, url_prefix="/api/shares")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(verification_bp, url_prefix="/api/verify")
    @app.get("/health")
    def health():
        return jsonify(status="ok", service="smartvault-api")
    return app
