from flask import g
from app.extensions import db
from app.models import Questao, OpcaoQuestao, Disciplina, AvaliacaoQuestao
from app.repositories.domain_repository import DomainRepository as Repo, serialize
from app.services.catalog_service import owner, linked
from app.utils.api import fields, require, text, integer, enum


def question_dict(obj):
    result = serialize(obj)
    result['opcoes'] = [serialize(option) for option in sorted(obj.opcoes, key=lambda option: option.ordem)]
    return result


class QuestionService:
    @staticmethod
    def write(data, id=None):
        obj = Repo.get(Questao, id, lock=True) if id else Questao(autor_id=g.usuario.id)
        if id:
            owner(obj)
        else:
            require(g.usuario.tipo == 'autor', 'Somente perfil autor cria questões.', 403)
        allowed = ['tipo', 'nivel_dificuldade', 'descricao', 'disciplina_id', 'quantidade_opcoes', 'opcoes']
        fields(data, allowed)
        state = {key: data.get(key, getattr(obj, key, None)) for key in allowed if key != 'opcoes'}
        state['tipo'] = enum(state['tipo'], 'tipo', ('aberta', 'multipla_escolha'))
        state['nivel_dificuldade'] = enum(state['nivel_dificuldade'], 'nivel_dificuldade', ('facil', 'media', 'dificil'))
        state['descricao'] = text(state['descricao'], 'descricao', 12000)
        state['disciplina_id'] = integer(state['disciplina_id'], 'disciplina_id')
        Repo.get(Disciplina, state['disciplina_id'], lock=True)
        if not id or state['disciplina_id'] != obj.disciplina_id:
            require(linked(obj.autor_id, state['disciplina_id']), 'Autor deve estar vinculado à disciplina.', 403)
        if id and (state['tipo'] != obj.tipo or state['disciplina_id'] != obj.disciplina_id):
            require(not Repo.exists(AvaliacaoQuestao, AvaliacaoQuestao.questao_id == id),
                    'Questão usada: tipo e disciplina não podem mudar; texto e alternativas podem.', 409)
        options = data.get('opcoes', [dict(texto=o.texto, correta=o.correta, ordem=o.ordem) for o in obj.opcoes] if id else [])
        require(isinstance(options, list) and len(options) <= 20, 'opcoes deve ser uma lista com até 20 alternativas.')
        if state['tipo'] == 'aberta':
            require(not options and state['quantidade_opcoes'] is None, 'Questão aberta não aceita alternativas nem quantidade_opcoes.')
        else:
            integer(state['quantidade_opcoes'], 'quantidade_opcoes', 2, 20)
            require(len(options) == state['quantidade_opcoes'], 'Quantidade de alternativas incompatível.')
            orders, correct = set(), 0
            for option in options:
                require(isinstance(option, dict), 'Cada opção deve ser objeto JSON.')
                fields(option, ['texto', 'correta', 'ordem'])
                text(option.get('texto'), 'texto', 4000)
                order = integer(option.get('ordem'), 'ordem', maximum=10000)
                require(order not in orders, 'Ordens de alternativas duplicadas.')
                require(type(option.get('correta')) is bool, 'correta deve ser booleano.')
                orders.add(order)
                correct += option['correta']
            require(correct == 1, 'Exatamente uma alternativa deve ser correta.')
        # Remove antes de inserir para não colidir na constraint de ordem.
        if id and 'opcoes' in data:
            obj.opcoes.clear()
            db.session.flush()
        for key, value in state.items():
            setattr(obj, key, value)
        if not id or 'opcoes' in data:
            obj.opcoes = [OpcaoQuestao(**option) for option in options]
        return question_dict(Repo.save(obj))

    @staticmethod
    def delete(id):
        obj = Repo.get(Questao, id, lock=True)
        owner(obj)
        require(not Repo.exists(AvaliacaoQuestao, AvaliacaoQuestao.questao_id == id), 'Questão utilizada em avaliação.', 409)
        db.session.delete(obj)
        db.session.commit()
        return {'mensagem': 'Questão removida.'}

    @staticmethod
    def listing(discipline_id):
        integer(discipline_id, 'disciplina_id')
        Repo.get(Disciplina, discipline_id)
        require(linked(g.usuario.id, discipline_id), 'Vínculo com a disciplina obrigatório, inclusive para admin.', 403)
        return Repo.paginate(db.select(Questao).where(Questao.disciplina_id == discipline_id).order_by(Questao.id), question_dict)
