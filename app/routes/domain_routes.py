from functools import partial
from flask import Blueprint
from app.controllers.domain_controller import DomainController as Controller

# Autenticação de todas as rotas centralizada em before_request.
domain_bp = Blueprint('domain', __name__, url_prefix='/api/v1')
for kind in ('cursos', 'disciplinas'):
    domain_bp.add_url_rule('/' + kind, kind + '_collection', partial(Controller.catalog, kind), methods=['GET', 'POST'])
    domain_bp.add_url_rule('/' + kind + '/<int:id>', kind + '_item', partial(Controller.catalog, kind), methods=['GET', 'PUT', 'PATCH', 'DELETE'])
domain_bp.get('/cursos/<int:id>/disciplinas')(Controller.course_disciplines)
for kind in ('cursos', 'disciplinas'):
    domain_bp.add_url_rule('/usuarios/<int:user_id>/' + kind, 'links_' + kind, partial(Controller.links, kind=kind), methods=['GET', 'PUT', 'DELETE'])
    domain_bp.add_url_rule('/usuarios/<int:user_id>/' + kind + '/<int:target>', 'link_' + kind, partial(Controller.links, kind=kind), methods=['PUT', 'DELETE'])
domain_bp.add_url_rule('/questoes', 'questions', Controller.questions, methods=['GET', 'POST'])
domain_bp.add_url_rule('/questoes/<int:id>', 'question', Controller.questions, methods=['PUT', 'PATCH', 'DELETE'])
domain_bp.get('/disciplinas/<int:discipline>/questoes')(Controller.questions)
domain_bp.add_url_rule('/avaliacoes', 'evaluations', Controller.evaluations, methods=['GET', 'POST'])
domain_bp.add_url_rule('/avaliacoes/<int:id>', 'evaluation', Controller.evaluations, methods=['GET', 'PUT', 'PATCH', 'DELETE'])
domain_bp.add_url_rule('/avaliacoes/<int:id>/questoes', 'evaluation_questions', Controller.evaluation_questions, methods=['GET', 'PUT'])
domain_bp.post('/avaliacoes/<int:id>/pdf')(Controller.pdf)
domain_bp.add_url_rule('/templates', 'templates', Controller.templates, methods=['GET', 'POST'])
domain_bp.add_url_rule('/templates/<int:id>', 'template', Controller.templates, methods=['GET', 'PUT', 'PATCH', 'DELETE'])
