from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal
from flask import g
from app.extensions import db
from app.models import Avaliacao, AvaliacaoQuestao, Questao, Curso, Disciplina
from app.models.evaluation import TIPOS_AVALIACAO
from app.repositories.domain_repository import DomainRepository as Repo, serialize
from app.services.catalog_service import owner, linked
from app.utils.api import fields, require, text, integer, enum, money, iso_date


class EvaluationService:
    @staticmethod
    def visible(id, lock=False):
        obj = Repo.get(Avaliacao, id, lock)
        # Não revela a existência de avaliações alheias.
        require(g.usuario.tipo == 'admin' or obj.autor_id == g.usuario.id, 'Avaliação não encontrada.', 404)
        return obj

    @staticmethod
    def listing(discipline=None, author=None):
        stmt = db.select(Avaliacao)
        if g.usuario.tipo != 'admin':
            stmt = stmt.where(Avaliacao.autor_id == g.usuario.id)
        if discipline is not None:
            stmt = stmt.where(Avaliacao.disciplina_id == discipline)
        if author is not None:
            stmt = stmt.where(Avaliacao.autor_id == author)
        return Repo.paginate(stmt.order_by(Avaliacao.id))

    @staticmethod
    def associations(obj, items, state):
        require(isinstance(items, list) and 1 <= len(items) <= 200, 'questoes deve conter de 1 a 200 associações.')
        ids, orders, total = set(), set(), Decimal('0.00')
        counts = {'aberta': 0, 'multipla_escolha': 0}
        result = []
        for item in items:
            require(isinstance(item, dict), 'Cada associação deve ser objeto JSON.')
            fields(item, ['questao_id', 'valor_questao', 'ordem'])
            id = integer(item.get('questao_id'), 'questao_id')
            order = integer(item.get('ordem'), 'ordem', maximum=10000)
            value = money(item.get('valor_questao'), 'valor_questao')
            require(id not in ids and order not in orders, 'Questões ou ordens duplicadas.')
            question = Repo.get(Questao, id, lock=True)
            require(question.disciplina_id == state['disciplina_id'], 'Questão de outra disciplina.')
            ids.add(id)
            orders.add(order)
            counts[question.tipo] += 1
            total += value
            result.append(dict(questao_id=id, ordem=order, valor_questao=value))
        require(counts['aberta'] == state['qtd_abertas'] and counts['multipla_escolha'] == state['qtd_multipla_escolha'], 'Contagens por tipo incompatíveis com as questões.')
        require(total == state['valor'], 'A soma das pontuações deve ser igual ao valor da avaliação.')
        return result

    @staticmethod
    def write(data, id=None):
        obj = EvaluationService.visible(id, lock=True) if id else Avaliacao(autor_id=g.usuario.id)
        if not id:
            require(g.usuario.tipo == 'autor', 'Somente autor cria avaliações.', 403)
        else:
            owner(obj)
        allowed = ['curso_id', 'disciplina_id', 'semestre', 'docente', 'data_avaliacao', 'data_elaboracao', 'tipo', 'valor', 'qtd_multipla_escolha', 'qtd_abertas']
        fields(data, allowed + ['questoes'])
        state = {key: data.get(key, getattr(obj, key, None)) for key in allowed}
        for key in ['curso_id', 'disciplina_id']:
            state[key] = integer(state[key], key)
        Repo.get(Curso, state['curso_id'], lock=True)
        discipline = Repo.get(Disciplina, state['disciplina_id'], lock=True)
        require(discipline.curso_id == state['curso_id'], 'Disciplina não pertence ao curso informado.')
        if not id or state['disciplina_id'] != obj.disciplina_id:
            require(linked(obj.autor_id, state['disciplina_id']), 'Autor deve estar vinculado à disciplina.', 403)
        state['semestre'] = text(state['semestre'], 'semestre', 20)
        state['docente'] = text(state['docente'], 'docente')
        state['tipo'] = enum(state['tipo'], 'tipo', TIPOS_AVALIACAO)
        for key in ['qtd_multipla_escolha', 'qtd_abertas']:
            state[key] = integer(state[key] if state[key] is not None or key in data else 0, key, 0, 200)
        state['valor'] = money(state['valor'], 'valor')
        for key in ['data_avaliacao', 'data_elaboracao']:
            if state[key] is None and key == 'data_elaboracao' and key not in data:
                state[key] = datetime.now(ZoneInfo('America/Bahia')).date()
            elif key in data or not id:
                state[key] = iso_date(state[key], key)
        items = data.get('questoes', [dict(questao_id=item.questao_id, valor_questao=str(item.valor_questao), ordem=item.ordem) for item in obj.questoes] if id else None)
        validated = EvaluationService.associations(obj, items, state)
        # Validação completa antecede qualquer escrita. Flush da remoção evita colisões de ordem.
        if id and 'questoes' in data:
            obj.questoes.clear()
            db.session.flush()
        for key, value in state.items():
            setattr(obj, key, value)
        if not id or 'questoes' in data:
            obj.questoes = [AvaliacaoQuestao(**item) for item in validated]
        return serialize(Repo.save(obj))

    @staticmethod
    def replace(id, data):
        fields(data, ['questoes'])
        require('questoes' in data, 'questoes obrigatório.')
        return EvaluationService.write(data, id)

    @staticmethod
    def delete(id):
        obj = EvaluationService.visible(id, lock=True)
        db.session.delete(obj)
        db.session.commit()
        return {'mensagem': 'Avaliação removida; questões preservadas.'}

    @staticmethod
    def questions(id):
        EvaluationService.visible(id)
        return Repo.paginate(db.select(AvaliacaoQuestao).where(AvaliacaoQuestao.avaliacao_id == id).order_by(AvaliacaoQuestao.ordem, AvaliacaoQuestao.id))
