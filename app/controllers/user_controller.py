from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.services.user_service import UsuarioService


def _responder(resultado, erro, sucesso_status=200):
    if erro:
        mensagem, status = erro
        return jsonify({"erro": mensagem}), status
    return jsonify(resultado), sucesso_status


def _obter_json():
    if not request.is_json:
        return None, (jsonify({"erro": "O corpo da requisição deve estar no formato JSON."}), 415)
    payload = request.get_json()
    if not isinstance(payload, dict):
        return None, (jsonify({"erro": "O corpo da requisição deve ser um objeto JSON."}), 400)
    return payload, None


class UsuarioController:
    @staticmethod
    def criar():
        payload, erro_json = _obter_json()
        if erro_json:
            return erro_json
        resultado, erro = UsuarioService.criar(payload)
        return _responder(resultado, erro, 201)

    @staticmethod
    def listar():
        try:
            page = int(request.args.get("page", 1))
            per_page = int(request.args.get("per_page", 10))
        except ValueError:
            return jsonify({"erro": "page e per_page devem ser números inteiros."}), 400
        busca = request.args.get("busca")
        return jsonify(UsuarioService.listar(page, per_page, busca)), 200

    @staticmethod
    def me():
        usuario_id = int(get_jwt_identity())
        resultado, erro = UsuarioService.obter(usuario_id)
        return _responder(resultado, erro)

    @staticmethod
    def buscar_por_id(usuario_id: int):
        atual_id = int(get_jwt_identity())
        if atual_id != usuario_id:
            return jsonify({"erro": "Você só pode consultar seus próprios dados por este endpoint."}), 403
        resultado, erro = UsuarioService.obter(usuario_id)
        return _responder(resultado, erro)

    @staticmethod
    def atualizar(usuario_id: int):
        atual_id = int(get_jwt_identity())
        if atual_id != usuario_id:
            return jsonify({"erro": "Apenas o próprio usuário pode alterar suas informações."}), 403
        payload, erro_json = _obter_json()
        if erro_json:
            return erro_json
        resultado, erro = UsuarioService.atualizar_proprio(usuario_id, payload)
        return _responder(resultado, erro)

    @staticmethod
    def alterar_senha():
        usuario_id = int(get_jwt_identity())
        payload, erro_json = _obter_json()
        if erro_json:
            return erro_json
        resultado, erro = UsuarioService.alterar_senha_propria(
            usuario_id, payload.get("senha_atual"), payload.get("nova_senha")
        )
        return _responder(resultado, erro)

    @staticmethod
    def resetar_senha(usuario_id: int):
        admin_id = int(get_jwt_identity())
        resultado, erro = UsuarioService.resetar_senha(usuario_id, admin_id)
        return _responder(resultado, erro)

    @staticmethod
    def remover(usuario_id: int):
        admin_id = int(get_jwt_identity())
        resultado, erro = UsuarioService.remover(usuario_id, admin_id)
        return _responder(resultado, erro)
