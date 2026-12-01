from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers.user_controller import UsuarioController
from app.utils.decorators import admin_required


usuarios_bp = Blueprint("usuarios", __name__, url_prefix="/api/v1/usuarios")

usuarios_bp.post("")(admin_required(UsuarioController.criar))
usuarios_bp.get("")(admin_required(UsuarioController.listar))
usuarios_bp.get("/me")(jwt_required()(UsuarioController.me))
usuarios_bp.patch("/me/senha")(jwt_required()(UsuarioController.alterar_senha))
usuarios_bp.get("/<int:usuario_id>")(jwt_required()(UsuarioController.buscar_por_id))
usuarios_bp.put("/<int:usuario_id>")(jwt_required()(UsuarioController.atualizar))
usuarios_bp.patch("/<int:usuario_id>/reset-senha")(admin_required(UsuarioController.resetar_senha))
usuarios_bp.delete("/<int:usuario_id>")(admin_required(UsuarioController.remover))
