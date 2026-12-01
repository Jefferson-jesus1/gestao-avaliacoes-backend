from sqlalchemy.dialects.mysql import INTEGER

from datetime import datetime

from app.extensions import db
from app.models.associations import usuario_curso, usuario_disciplina


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    nome = db.Column(db.String(150), nullable=False)
    tipo = db.Column(db.Enum("admin", "autor", name="tipo_usuario"), nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    criado_em = db.Column(db.DateTime, nullable=False, default=datetime.now)
    atualizado_em = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now,
        onupdate=datetime.now,
    )

    cursos = db.relationship("Curso", secondary=usuario_curso, back_populates="usuarios")
    disciplinas = db.relationship(
        "Disciplina", secondary=usuario_disciplina, back_populates="usuarios"
    )
    questoes = db.relationship("Questao", back_populates="autor", passive_deletes=True)
    avaliacoes = db.relationship("Avaliacao", back_populates="autor", passive_deletes=True)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "nome": self.nome,
            "tipo": self.tipo,
            "criado_em": self.criado_em.isoformat() if self.criado_em else None,
            "atualizado_em": self.atualizado_em.isoformat() if self.atualizado_em else None,
        }
