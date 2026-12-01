from sqlalchemy.dialects.mysql import INTEGER

from app.extensions import db


TIPOS_AVALIACAO = (
    "AV1",
    "AV1-SEGUNDA-CHAMADA",
    "AV1-ADAPTADA",
    "AV1-ADAPTADA-SEGUNDA-CHAMADA",
    "AV2",
    "AV2-SEGUNDA-CHAMADA",
    "AV2-ADAPTADA",
    "AV2-ADAPTADA-SEGUNDA-CHAMADA",
    "FINAL",
    "FINAL-SEGUNDA-CHAMADA",
    "FINAL-ADAPTADA",
    "FINAL-ADAPTADA-SEGUNDA-CHAMADA",
)


class Avaliacao(db.Model):
    __tablename__ = "avaliacoes"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    __table_args__ = (
        db.CheckConstraint('valor > 0', name='ck_avaliacao_valor'),
        db.CheckConstraint('(qtd_multipla_escolha + qtd_abertas) > 0', name='ck_avaliacao_qtd_questoes'),
    )

    curso_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("cursos.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)
    disciplina_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("disciplinas.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)
    autor_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("usuarios.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)
    semestre = db.Column(db.String(20), nullable=False)
    docente = db.Column(db.String(150), nullable=False)
    data_avaliacao = db.Column(db.Date, nullable=False)
    data_elaboracao = db.Column(db.Date, nullable=False)
    tipo = db.Column(db.Enum(*TIPOS_AVALIACAO, name="tipo_avaliacao"), nullable=False)
    valor = db.Column(db.Numeric(5, 2), nullable=False)
    qtd_multipla_escolha = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), nullable=False, default=0)
    qtd_abertas = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), nullable=False, default=0)

    curso = db.relationship("Curso", back_populates="avaliacoes")
    disciplina = db.relationship("Disciplina", back_populates="avaliacoes")
    autor = db.relationship("Usuario", back_populates="avaliacoes")
    questoes = db.relationship("AvaliacaoQuestao", back_populates="avaliacao", cascade="all, delete-orphan")


class AvaliacaoQuestao(db.Model):
    __tablename__ = "avaliacao_questoes"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    avaliacao_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("avaliacoes.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True)
    questao_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("questoes.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)
    valor_questao = db.Column(db.Numeric(5, 2), nullable=False)
    ordem = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), nullable=False)

    avaliacao = db.relationship("Avaliacao", back_populates="questoes")
    questao = db.relationship("Questao", back_populates="avaliacoes")

    __table_args__ = (
        db.CheckConstraint('valor_questao > 0', name='ck_avaliacao_questao_valor'),
        db.UniqueConstraint("avaliacao_id", "questao_id", name="uq_avaliacao_questao"),
        db.UniqueConstraint("avaliacao_id", "ordem", name="uq_avaliacao_ordem"),
    )
