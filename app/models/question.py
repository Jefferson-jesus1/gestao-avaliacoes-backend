from sqlalchemy.dialects.mysql import INTEGER

from app.extensions import db


class Questao(db.Model):
    __tablename__ = "questoes"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    __table_args__ = (db.CheckConstraint(
        "(tipo = 'aberta' AND quantidade_opcoes IS NULL) OR "
        "(tipo = 'multipla_escolha' AND quantidade_opcoes IS NOT NULL AND quantidade_opcoes >= 2)",
        name='ck_questao_quantidade_opcoes'),)

    tipo = db.Column(db.Enum("aberta", "multipla_escolha", name="tipo_questao"), nullable=False)
    nivel_dificuldade = db.Column(db.Enum("facil", "media", "dificil", name="nivel_questao"), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    disciplina_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("disciplinas.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)
    autor_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("usuarios.id", ondelete="RESTRICT", onupdate="CASCADE"), nullable=False, index=True)
    quantidade_opcoes = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), nullable=True)

    disciplina = db.relationship("Disciplina", back_populates="questoes")
    autor = db.relationship("Usuario", back_populates="questoes")
    opcoes = db.relationship("OpcaoQuestao", back_populates="questao", cascade="all, delete-orphan")
    avaliacoes = db.relationship("AvaliacaoQuestao", back_populates="questao", passive_deletes=True)


class OpcaoQuestao(db.Model):
    __tablename__ = "opcoes_questao"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    questao_id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), db.ForeignKey("questoes.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True)
    texto = db.Column(db.Text, nullable=False)
    correta = db.Column(db.Boolean, nullable=False, default=False)
    ordem = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), nullable=False)

    questao = db.relationship("Questao", back_populates="opcoes")

    __table_args__ = (db.UniqueConstraint("questao_id", "ordem", name="uq_opcao_questao_ordem"),)
