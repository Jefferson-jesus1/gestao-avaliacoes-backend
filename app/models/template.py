from sqlalchemy.dialects.mysql import INTEGER

from app.extensions import db


class TemplateAvaliacao(db.Model):
    __tablename__ = "templates_avaliacao"

    id = db.Column(db.Integer().with_variant(INTEGER(unsigned=True), "mysql"), primary_key=True)
    nome = db.Column(db.String(150), nullable=False, unique=True)
    nome_arquivo = db.Column(db.String(255), nullable=False, unique=True)
