from sqlalchemy import func, or_

from app.extensions import db
from app.models.user import Usuario


class UsuarioRepository:
    @staticmethod
    def buscar_por_id(usuario_id: int) -> Usuario | None:
        return db.session.get(Usuario, usuario_id)

    @staticmethod
    def buscar_por_email(email: str) -> Usuario | None:
        stmt = db.select(Usuario).where(func.lower(Usuario.email) == email.lower())
        return db.session.scalar(stmt)

    @staticmethod
    def listar_paginado(page: int, per_page: int, busca: str | None = None):
        stmt = db.select(Usuario).order_by(Usuario.id.asc())
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(or_(Usuario.nome.ilike(termo), Usuario.email.ilike(termo)))

        return db.paginate(
            stmt,
            page=page,
            per_page=per_page,
            max_per_page=100,
            error_out=False,
        )

    @staticmethod
    def criar(usuario: Usuario) -> Usuario:
        db.session.add(usuario)
        db.session.commit()
        return usuario

    @staticmethod
    def salvar(usuario: Usuario) -> Usuario:
        db.session.add(usuario)
        db.session.commit()
        return usuario

    @staticmethod
    def remover(usuario: Usuario) -> None:
        db.session.delete(usuario)
        db.session.commit()

    @staticmethod
    def possui_questoes(usuario_id: int) -> bool:
        from app.models.question import Questao

        stmt = db.select(Questao.id).where(Questao.autor_id == usuario_id).limit(1)
        return db.session.scalar(stmt) is not None

    @staticmethod
    def possui_avaliacoes(usuario_id: int) -> bool:
        from app.models.evaluation import Avaliacao

        stmt = db.select(Avaliacao.id).where(Avaliacao.autor_id == usuario_id).limit(1)
        return db.session.scalar(stmt) is not None
