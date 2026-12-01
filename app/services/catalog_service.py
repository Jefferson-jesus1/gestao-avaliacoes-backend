"""Regras de cursos, disciplinas e vínculos administrados por admin."""
from flask import g
from app.extensions import db
from app.models import Curso, Disciplina, Usuario, Questao, Avaliacao
from app.models.associations import usuario_curso, usuario_disciplina
from app.repositories.domain_repository import DomainRepository as Repo, serialize
from app.utils.api import fields, require, text, integer, enum


def admin():
    require(g.usuario.tipo == 'admin', 'Somente admin pode executar esta operação.', 403)


def owner(obj):
    require(g.usuario.tipo == 'admin' or g.usuario.id == obj.autor_id, 'Operação permitida somente ao autor ou admin.', 403)


def linked(user_id, discipline_id):
    return db.session.scalar(db.select(usuario_disciplina.c.usuario_id).where(
        usuario_disciplina.c.usuario_id == user_id, usuario_disciplina.c.disciplina_id == discipline_id)) is not None


class CatalogService:
    MODELS = {'cursos': Curso, 'disciplinas': Disciplina}

    @staticmethod
    def write(kind, data, id=None):
        admin()
        model = CatalogService.MODELS[kind]
        obj = Repo.get(model, id, lock=True) if id else model()
        allowed = ['nome', 'descricao', 'formato_aula'] if model is Curso else ['nome', 'descricao', 'carga_horaria', 'turno', 'curso_id']
        fields(data, allowed)
        state = {key: data.get(key, getattr(obj, key, None)) for key in allowed}
        state['nome'] = text(state['nome'], 'nome')
        state['descricao'] = text(state['descricao'], 'descricao', 12000)
        if model is Curso:
            state['formato_aula'] = enum(state['formato_aula'], 'formato_aula', ('presencial', 'EAD', 'semi-presencial'))
        else:
            state['carga_horaria'] = integer(state['carga_horaria'], 'carga_horaria', maximum=10000)
            state['turno'] = enum(state['turno'], 'turno', ('Vespertino', 'Noturno'))
            state['curso_id'] = integer(state['curso_id'], 'curso_id')
            Repo.get(Curso, state['curso_id'], lock=True)
            if id and state['curso_id'] != obj.curso_id:
                require(not Repo.exists(Avaliacao, Avaliacao.disciplina_id == id),
                        'Disciplina com avaliações não pode mudar de curso.', 409)
        for key, value in state.items():
            setattr(obj, key, value)
        return serialize(Repo.save(obj))

    @staticmethod
    def delete(kind, id):
        admin()
        model = CatalogService.MODELS[kind]
        obj = Repo.get(model, id, lock=True)
        if model is Curso:
            blocked = (Repo.exists(Disciplina, Disciplina.curso_id == id) or
                       Repo.exists(Avaliacao, Avaliacao.curso_id == id) or
                       db.session.scalar(db.select(usuario_curso.c.usuario_id).where(usuario_curso.c.curso_id == id).limit(1)) is not None)
        else:
            blocked = (Repo.exists(Questao, Questao.disciplina_id == id) or
                       Repo.exists(Avaliacao, Avaliacao.disciplina_id == id) or
                       db.session.scalar(db.select(usuario_disciplina.c.usuario_id).where(usuario_disciplina.c.disciplina_id == id).limit(1)) is not None)
        require(not blocked, 'Recurso possui dependentes ou usuários vinculados.', 409)
        db.session.delete(obj)
        db.session.commit()
        return {'mensagem': 'Recurso removido.'}

    @staticmethod
    def links(user_id, kind, method, ids=None):
        user = Repo.get(Usuario, user_id, lock=method != 'GET')
        require(g.usuario.tipo == 'admin' or (method == 'GET' and g.usuario.id == user_id), 'Acesso a vínculos negado.', 403)
        model, table, fk = (Curso, usuario_curso, usuario_curso.c.curso_id) if kind == 'cursos' else (Disciplina, usuario_disciplina, usuario_disciplina.c.disciplina_id)
        if method == 'GET':
            return Repo.paginate(db.select(model).join(table, model.id == fk).where(table.c.usuario_id == user_id).order_by(model.id))
        require(isinstance(ids, list) and 1 <= len(ids) <= 100, 'ids deve ser uma lista de 1 a 100 IDs.')
        for id in ids:
            integer(id, 'id')
        require(len(ids) == len(set(ids)), 'IDs duplicados no lote.')
        # Valida o lote inteiro antes de modificar qualquer vínculo.
        for id in ids:
            Repo.get(model, id, lock=True)
        for id in ids:
            condition = (table.c.usuario_id == user.id) & (fk == id)
            existing = db.session.scalar(db.select(table.c.usuario_id).where(condition)) is not None
            if method == 'PUT' and not existing:
                db.session.execute(table.insert().values(**{'usuario_id': user.id, fk.name: id}))
            elif method == 'DELETE' and existing:
                db.session.execute(table.delete().where(condition))
        db.session.commit()
        return {'mensagem': 'Vínculos atualizados (operação idempotente).'}
