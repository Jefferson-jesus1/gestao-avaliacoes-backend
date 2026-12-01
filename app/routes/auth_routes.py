from flask import Blueprint

from app.controllers.auth_controller import AuthController


auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")
auth_bp.post("/login")(AuthController.login)
