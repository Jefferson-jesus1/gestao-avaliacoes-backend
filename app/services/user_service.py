from flask import current_app
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import Usuario
from app.repositories.user_repository import UsuarioRepository
from app.utils.passwords import PasswordHasher
from app.utils.api import fields
from app.utils.validators import validate_email, validate_password


class UsuarioService:
    TIPOS_VALIDOS = {"admin", "autor"}

    @staticmethod
    def criar(payload: dict):
        obrigatorios = ["email", "nome", "tipo", "senha"]
        fields(payload, obrigatorios)
        ausentes = [campo for campo in obrigatorios if not payload.get(campo)]
        if ausentes:
            return None, (f"Campos obrigatórios ausentes: {', '.join(ausentes)}.", 400)

        if not all(isinstance(payload[campo], str) for campo in obrigatorios):
            return None, ("E-mail, nome, tipo e senha devem ser textos.", 400)

        email = payload["email"].strip().lower()
        nome = payload["nome"].strip()
        tipo = payload["tipo"].strip().lower()
        senha = payload["senha"]

        if not validate_email(email):
            return None, ("E-mail inválido.", 400)
        if not nome or len(nome) > 150:
            return None, ("O nome é obrigatório e deve possuir no máximo 150 caracteres.", 400)
        if tipo not in UsuarioService.TIPOS_VALIDOS:
            return None, ("Tipo deve ser 'admin' ou 'autor'.", 400)
        senha_ok, erro_senha = validate_password(senha)
        if not senha_ok:
            return None, (erro_senha, 400)
        if UsuarioRepository.buscar_por_email(email):
            return None, ("Já existe um usuário cadastrado com este e-mail.", 409)

        usuario = Usuario(
            email=email,
            nome=nome,
            tipo=tipo,
            senha_hash=PasswordHasher.hash(senha),
        )
        try:
            UsuarioRepository.criar(usuario)
        except IntegrityError:
            db.session.rollback()
            return None, ("Já existe um usuário cadastrado com este e-mail.", 409)

        return usuario.to_dict(), None

    @staticmethod
    def obter(usuario_id: int):
        usuario = UsuarioRepository.buscar_por_id(usuario_id)
        if not usuario:
            return None, ("Usuário não encontrado.", 404)
        return usuario.to_dict(), None

    @staticmethod
    def listar(page: int, per_page: int, busca: str | None):
        page = max(page, 1)
        per_page = min(max(per_page, 1), 100)
        paginacao = UsuarioRepository.listar_paginado(page, per_page, busca)
        return {
            "dados": [u.to_dict() for u in paginacao.items],
            "paginacao": {
                "pagina": paginacao.page,
                "por_pagina": paginacao.per_page,
                "total_itens": paginacao.total,
                "total_paginas": paginacao.pages,
                "tem_proxima": paginacao.has_next,
                "tem_anterior": paginacao.has_prev,
            },
        }

    @staticmethod
    def atualizar_proprio(usuario_id: int, payload: dict):
        usuario = UsuarioRepository.buscar_por_id(usuario_id)
        if not usuario:
            return None, ("Usuário não encontrado.", 404)

        campos_permitidos = {"email", "nome"}
        enviados = set(payload.keys())
        proibidos = enviados - campos_permitidos
        if proibidos:
            return None, (
                "Campos não permitidos nesta operação: " + ", ".join(sorted(proibidos)) + ".",
                400,
            )
        if not enviados:
            return None, ("Informe pelo menos um campo para atualização.", 400)

        for campo in enviados:
            if not isinstance(payload[campo], str):
                return None, (f"O campo '{campo}' deve ser um texto.", 400)

        if "email" in payload:
            email = payload["email"].strip().lower()
            if not validate_email(email):
                return None, ("E-mail inválido.", 400)
            existente = UsuarioRepository.buscar_por_email(email)
            if existente and existente.id != usuario.id:
                return None, ("Já existe um usuário cadastrado com este e-mail.", 409)
            usuario.email = email

        if "nome" in payload:
            nome = payload["nome"].strip()
            if not nome or len(nome) > 150:
                return None, ("O nome é obrigatório e deve possuir no máximo 150 caracteres.", 400)
            usuario.nome = nome

        try:
            UsuarioRepository.salvar(usuario)
        except IntegrityError:
            db.session.rollback()
            return None, ("Já existe um usuário cadastrado com este e-mail.", 409)

        return usuario.to_dict(), None

    @staticmethod
    def alterar_senha_propria(usuario_id: int, senha_atual: str, nova_senha: str):
        usuario = UsuarioRepository.buscar_por_id(usuario_id)
        if not usuario:
            return None, ("Usuário não encontrado.", 404)
        if not senha_atual or not nova_senha:
            return None, ("Senha atual e nova senha são obrigatórias.", 400)
        if not isinstance(senha_atual, str) or not isinstance(nova_senha, str):
            return None, ("Senha atual e nova senha devem ser textos.", 400)
        if not PasswordHasher.verify(senha_atual, usuario.senha_hash):
            return None, ("A senha atual está incorreta.", 401)
        if PasswordHasher.verify(nova_senha, usuario.senha_hash):
            return None, ("A nova senha deve ser diferente da senha atual.", 400)

        senha_ok, erro_senha = validate_password(nova_senha)
        if not senha_ok:
            return None, (erro_senha, 400)

        usuario.senha_hash = PasswordHasher.hash(nova_senha)
        UsuarioRepository.salvar(usuario)
        return {"mensagem": "Senha alterada com sucesso."}, None

    @staticmethod
    def resetar_senha(usuario_id: int, admin_id: int):
        usuario = UsuarioRepository.buscar_por_id(usuario_id)
        if not usuario:
            return None, ("Usuário não encontrado.", 404)
        if usuario.id == admin_id:
            return None, ("O administrador deve usar a alteração de senha própria para modificar sua senha.", 400)

        senha_padrao = current_app.config["DEFAULT_RESET_PASSWORD"]
        senha_ok, erro_senha = validate_password(senha_padrao)
        if not senha_ok:
            return None, (f"Senha padrão configurada é inválida: {erro_senha}", 500)

        usuario.senha_hash = PasswordHasher.hash(senha_padrao)
        UsuarioRepository.salvar(usuario)
        return {
            "mensagem": "Senha redefinida com sucesso para a senha padrão configurada.",
            "aviso": "O usuário deve alterar a senha após o próximo acesso.",
        }, None

    @staticmethod
    def remover(usuario_id: int, admin_id: int):
        usuario = UsuarioRepository.buscar_por_id(usuario_id)
        if not usuario:
            return None, ("Usuário não encontrado.", 404)
        if usuario.id == admin_id:
            return None, ("Um administrador não pode remover a si próprio.", 400)
        if UsuarioRepository.possui_questoes(usuario.id) or UsuarioRepository.possui_avaliacoes(usuario.id):
            return None, (
                "Usuário não pode ser removido porque possui questões ou avaliações criadas.",
                409,
            )

        try:
            UsuarioRepository.remover(usuario)
        except IntegrityError:
            db.session.rollback()
            return None, (
                "Usuário não pode ser removido porque possui vínculos que impedem a exclusão.",
                409,
            )

        return {"mensagem": "Usuário removido com sucesso."}, None
