from flask import jsonify, request

from app.services.auth_service import AuthService


class AuthController:
    @staticmethod
    def login():
        if not request.is_json:
            return jsonify({"erro": "O corpo da requisição deve estar no formato JSON."}), 415
        payload = request.get_json()
        if not isinstance(payload, dict):
            return jsonify({"erro": "O corpo da requisição deve ser um objeto JSON."}), 400
        resultado, erro = AuthService.autenticar(payload.get("email"), payload.get("senha"))
        if erro:
            mensagem, status = erro
            return jsonify({"erro": mensagem}), status
        return jsonify(resultado), 200
