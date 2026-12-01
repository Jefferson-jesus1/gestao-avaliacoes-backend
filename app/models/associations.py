from sqlalchemy.dialects.mysql import INTEGER

from app.extensions import db


usuario_curso = db.Table(
    "usuario_curso",
    db.Column("usuario_id", db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("usuarios.id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True),
    db.Column("curso_id", db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("cursos.id", ondelete="RESTRICT", onupdate="CASCADE"), primary_key=True),
)

usuario_disciplina = db.Table(
    "usuario_disciplina",
    db.Column("usuario_id", db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("usuarios.id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True),
    db.Column("disciplina_id", db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("disciplinas.id", ondelete="RESTRICT", onupdate="CASCADE"), primary_key=True),
)
