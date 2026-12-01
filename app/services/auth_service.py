from flask_jwt_extended import create_access_token

from app.repositories.user_repository import UsuarioRepository
from app.utils.passwords import PasswordHasher


class AuthService:
    @staticmethod
    def autenticar(email: str, senha: str):
        if not email or not senha:
            return None, ("E-mail e senha são obrigatórios.", 400)
        if not isinstance(email, str) or not isinstance(senha, str):
            return None, ("E-mail e senha devem ser textos.", 400)

        usuario = UsuarioRepository.buscar_por_email(email.strip())
        if not usuario or not PasswordHasher.verify(senha, usuario.senha_hash):
            return None, ("Credenciais inválidas.", 401)

        token = create_access_token(
            identity=str(usuario.id),
            additional_claims={"tipo": usuario.tipo, "email": usuario.email},
        )
        return {"token": token, "tipo": "Bearer", "usuario": usuario.to_dict()}, None
