from sqlalchemy.dialects.mysql import INTEGER

from app.extensions import db
from app.models.associations import usuario_disciplina


class Disciplina(db.Model):
    __tablename__ = "disciplinas"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    carga_horaria = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), nullable=False)
    turno = db.Column(db.Enum("Vespertino", "Noturno", name="turno_disciplina"), nullable=False)
    curso_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("cursos.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)

    curso = db.relationship("Curso", back_populates="disciplinas")
    usuarios = db.relationship(
        "Usuario", secondary=usuario_disciplina, back_populates="disciplinas"
    )
    questoes = db.relationship("Questao", back_populates="disciplina", passive_deletes=True)
    avaliacoes = db.relationship("Avaliacao", back_populates="disciplina", passive_deletes=True)

    __table_args__ = (db.UniqueConstraint("curso_id", "nome", name="uq_disciplina_curso_nome"),)
