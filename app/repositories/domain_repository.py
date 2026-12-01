"""Consultas SQL compartilhadas; serviços definem filtros de autorização."""
from datetime import date, datetime
from decimal import Decimal
from app.extensions import db
from app.utils.api import require, query_int


def serialize(obj):
    data = {}
    for column in obj.__table__.columns:
        value = getattr(obj, column.name)
        if isinstance(value, (date, datetime)):
            value = value.isoformat()
        elif isinstance(value, Decimal):
            value = format(value, '.2f')
        data[column.name] = value
    data.pop('senha_hash', None)
    return data


class DomainRepository:
    @staticmethod
    def get(model, id, lock=False):
        stmt = db.select(model).where(model.id == id)
        if lock:
            stmt = stmt.with_for_update()
        obj = db.session.scalar(stmt)
        require(obj is not None, 'Recurso não encontrado.', 404)
        return obj

    @staticmethod
    def exists(model, *conditions):
        return db.session.scalar(db.select(model.id).where(*conditions).limit(1)) is not None

    @staticmethod
    def paginate(stmt, serializer=serialize):
        page = query_int('page', 1)
        size = min(query_int('per_page', 10), 100)
        result = db.paginate(stmt, page=page, per_page=size, max_per_page=100, error_out=False)
        return {'dados': [serializer(obj) for obj in result.items], 'paginacao': {
            'pagina': result.page, 'por_pagina': result.per_page, 'total_itens': result.total,
            'total_paginas': result.pages, 'tem_proxima': result.has_next, 'tem_anterior': result.has_prev}}

    @staticmethod
    def save(obj):
        db.session.add(obj)
        db.session.commit()
        return obj
