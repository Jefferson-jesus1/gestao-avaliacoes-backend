from sqlalchemy.dialects.mysql import INTEGER

from app.extensions import db
from app.models.associations import usuario_curso


class Curso(db.Model):
    __tablename__ = "cursos"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    nome = db.Column(db.String(150), nullable=False, unique=True)
    descricao = db.Column(db.Text, nullable=False)
    formato_aula = db.Column(
        db.Enum("presencial", "EAD", "semi-presencial", name="formato_aula"),
        nullable=False,
    )

    usuarios = db.relationship("Usuario", secondary=usuario_curso, back_populates="cursos")
    disciplinas = db.relationship("Disciplina", back_populates="curso", passive_deletes=True)
    avaliacoes = db.relationship("Avaliacao", back_populates="curso", passive_deletes=True)
