"""Adaptação HTTP: JSON e query params; regras ficam nos serviços."""
from flask import request
from app.extensions import db
from app.models import Curso, Disciplina, TemplateAvaliacao
from app.repositories.domain_repository import DomainRepository as Repo, serialize
from app.services.catalog_service import CatalogService
from app.services.question_service import QuestionService
from app.services.evaluation_service import EvaluationService
from app.services.template_service import TemplateService
from app.services.pdf_service import PdfService
from app.utils.api import body, fields, query_int


class DomainController:
    @staticmethod
    def catalog(kind, id=None):
        if request.method == 'GET':
            model = CatalogService.MODELS[kind]
            if id:
                return serialize(Repo.get(model, id))
            stmt = db.select(model)
            if kind == 'disciplinas':
                course = query_int('curso_id')
                if course:
                    Repo.get(Curso, course)
                    stmt = stmt.where(Disciplina.curso_id == course)
            return Repo.paginate(stmt.order_by(model.id))
        if request.method == 'DELETE':
            return CatalogService.delete(kind, id)
        return CatalogService.write(kind, body(), id), 200 if id else 201

    @staticmethod
    def course_disciplines(id):
        Repo.get(Curso, id)
        return Repo.paginate(db.select(Disciplina).where(Disciplina.curso_id == id).order_by(Disciplina.id))

    @staticmethod
    def links(user_id, kind, target=None):
        data = None
        if request.method != 'GET':
            if target is None:
                payload = body()
                fields(payload, ['ids'])
                data = payload.get('ids')
            else:
                data = [target]
        return CatalogService.links(user_id, kind, request.method, data)

    @staticmethod
    def questions(id=None, discipline=None):
        if request.method == 'GET':
            return QuestionService.listing(discipline or query_int('disciplina_id'))
        if request.method == 'DELETE':
            return QuestionService.delete(id)
        return QuestionService.write(body(), id), 200 if id else 201

    @staticmethod
    def evaluations(id=None):
        if request.method == 'GET':
            return serialize(EvaluationService.visible(id)) if id else EvaluationService.listing(query_int('disciplina_id'), query_int('autor_id'))
        if request.method == 'DELETE':
            return EvaluationService.delete(id)
        return EvaluationService.write(body(), id), 200 if id else 201

    @staticmethod
    def evaluation_questions(id):
        if request.method == 'GET':
            return EvaluationService.questions(id)
        return EvaluationService.replace(id, body())

    @staticmethod
    def templates(id=None):
        if request.method == 'GET':
            if id:
                obj = Repo.get(TemplateAvaliacao, id)
                with TemplateService.lock():
                    content = TemplateService.read(obj)
                return dict(serialize(obj), conteudo=content)
            return Repo.paginate(db.select(TemplateAvaliacao).order_by(TemplateAvaliacao.id))
        if request.method == 'DELETE':
            return TemplateService.delete(id)
        return TemplateService.write(body(), id), 200 if id else 201

    @staticmethod
    def pdf(id):
        data = body()
        fields(data, ['template_id'])
        return PdfService.generate(id, data.get('template_id'))
