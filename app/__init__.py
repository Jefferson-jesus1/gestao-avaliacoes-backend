from flask import Flask, jsonify, g, request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError
from app.utils.api import ApiError
from sqlalchemy.exc import SQLAlchemyError

from app.config import Config
from app.extensions import db, jwt


def create_app(config_override: dict | None = None) -> Flask:
    app = Flask(__name__, static_folder=None)

    if config_override is None:
        Config.validate()
        app.config.from_object(Config)
    else:
        app.config.from_object(Config)
        app.config.update(config_override)

    db.init_app(app)
    jwt.init_app(app)

    # Importa todos os models para registrar o metadata no SQLAlchemy.
    from app import models  # noqa: F401
    from app.routes.auth_routes import auth_bp
    from app.routes.user_routes import usuarios_bp

    from app.routes.domain_routes import domain_bp
    app.register_blueprint(domain_bp)

    @app.before_request
    def autenticar_usuario_atual():
        if request.endpoint and request.endpoint != 'auth.login':
            verify_jwt_in_request()
            from app.models.user import Usuario
            identity = get_jwt_identity()
            if (not isinstance(identity, str) or not identity.isascii()
                    or not identity.isdigit() or len(identity) > 10
                    or not 1 <= int(identity) <= 4294967295):
                return jsonify(erro='Identidade inválida.'), 401
            g.usuario = db.session.get(Usuario, int(identity))
            if g.usuario is None:
                return jsonify(erro='Usuário do token não existe mais.'), 401

    @app.errorhandler(ApiError)
    def erro_negocio(exc):
        db.session.rollback()
        return jsonify(erro=exc.message), exc.status

    @app.errorhandler(IntegrityError)
    def conflito_banco(exc):
        db.session.rollback()
        return jsonify(erro='Conflito de unicidade ou dependências.'), 409

    @app.errorhandler(HTTPException)
    def erro_http(exc):
        return jsonify(erro=exc.description), exc.code

    app.register_blueprint(auth_bp)
    app.register_blueprint(usuarios_bp)

    @jwt.unauthorized_loader
    def jwt_ausente(mensagem):
        return jsonify({"erro": "Token JWT obrigatório.", "detalhe": mensagem}), 401

    @jwt.invalid_token_loader
    def jwt_invalido(mensagem):
        return jsonify({"erro": "Token JWT inválido.", "detalhe": mensagem}), 401

    @jwt.expired_token_loader
    def jwt_expirado(jwt_header, jwt_payload):
        return jsonify({"erro": "Token JWT expirado."}), 401

    @app.errorhandler(404)
    def nao_encontrado(_):
        return jsonify({"erro": "Recurso não encontrado."}), 404

    @app.errorhandler(405)
    def metodo_nao_permitido(_):
        return jsonify({"erro": "Método HTTP não permitido para este endpoint."}), 405

    @app.errorhandler(SQLAlchemyError)
    def erro_banco(_):
        db.session.rollback()
        return jsonify({"erro": "Erro interno de persistência."}), 500

    @app.errorhandler(Exception)
    def erro_inesperado(exc):
        app.logger.exception("Erro não tratado: %s", exc)
        return jsonify({"erro": "Erro interno do servidor."}), 500

    return app
