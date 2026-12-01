"""Testes HTTP de comportamento integrados; nenhum banco da equipe é utilizado."""
import base64
from copy import deepcopy
from io import BytesIO
from pathlib import Path

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from pypdf import PdfReader

from app.extensions import db
from app.models import Usuario, Curso, Disciplina, Questao, Avaliacao, TemplateAvaliacao
from app.models.evaluation import TIPOS_AVALIACAO
from app.services.template_service import TemplateService
from app.utils.passwords import PasswordHasher

PREFIX = '/api/v1'
ROOT = Path(__file__).resolve().parents[1]


def headers(token):
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture()
def api(client, app, admin_token, autor_token, tmp_path):
    app.config['TEMPLATE_DIR'] = str(tmp_path / 'templates')
    with app.app_context():
        third = Usuario(email='segundo@test.local', nome='Segundo', tipo='autor', senha_hash=PasswordHasher.hash('Segundo@123'))
        outsider = Usuario(email='fora@test.local', nome='Sem vínculo', tipo='autor', senha_hash=PasswordHasher.hash('Fora@123'))
        db.session.add_all([third, outsider])
        db.session.commit()
    login2 = client.post(PREFIX + '/auth/login', json=dict(email='segundo@test.local', senha='Segundo@123'))
    assert login2.status_code == 200, login2.json
    token2 = login2.json['token']
    outside_token = client.post(PREFIX + '/auth/login', json=dict(email='fora@test.local', senha='Fora@123')).json['token']

    class API:
        admin, author, second, outside = admin_token, autor_token, token2, outside_token

        def call(self, method, url, data=None, token=None):
            return client.open(PREFIX + url, method=method, json=data, headers=headers(token or self.admin))

        def ok(self, method, url, data=None, token=None, status=200):
            response = self.call(method, url, data, token)
            assert response.status_code == status, response.json
            return response.json

    api = API()
    api.course = api.ok('POST', '/cursos', dict(nome='ADS', descricao='Curso', formato_aula='presencial'), status=201)['id']
    api.discipline = api.ok('POST', '/disciplinas', dict(nome='Backend', descricao='APIs', curso_id=api.course, carga_horaria=60, turno='Noturno'), status=201)['id']
    api.ok('PUT', f'/usuarios/2/disciplinas/{api.discipline}')
    api.ok('PUT', f'/usuarios/3/disciplinas/{api.discipline}')
    api.open_payload = dict(tipo='aberta', nivel_dificuldade='media', descricao='Explique a autenticação e os vínculos.', disciplina_id=api.discipline)
    api.mc_payload = dict(tipo='multipla_escolha', nivel_dificuldade='facil', descricao='Qual método cria recursos?', disciplina_id=api.discipline, quantidade_opcoes=2,
                          opcoes=[dict(texto='POST', correta=True, ordem=1), dict(texto='GET', correta=False, ordem=2)])
    api.q1 = api.ok('POST', '/questoes', api.open_payload, api.author, 201)['id']
    api.q2 = api.ok('POST', '/questoes', api.mc_payload, api.second, 201)['id']
    api.evaluation = dict(curso_id=api.course, disciplina_id=api.discipline, semestre='2026.2', docente='Docente João', data_avaliacao='2026-11-29', tipo='AV2', valor='10.00', qtd_abertas=1, qtd_multipla_escolha=1,
                          questoes=[dict(questao_id=api.q1, valor_questao='6.00', ordem=1), dict(questao_id=api.q2, valor_questao='4.00', ordem=2)])
    return api


def create_evaluation(api):
    return api.ok('POST', '/avaliacoes', api.evaluation, api.author, 201)['id']


def create_template(api, name='modelo_institucional.html'):
    return api.ok('POST', '/templates', dict(nome=name, nome_arquivo=name, conteudo=(ROOT / 'templates_avaliacao' / name).read_text()), status=201)['id']


@pytest.mark.parametrize('url', ['/cursos', '/disciplinas', '/questoes?disciplina_id=1', '/avaliacoes', '/templates', '/usuarios/2/cursos', '/avaliacoes/1/questoes'])
def test_all_business_requires_jwt(client, url):
    assert client.get(PREFIX + url).status_code == 401


def test_removed_user_and_live_role(api, app):
    with app.app_context():
        admin = db.session.get(Usuario, 1)
        admin.tipo = 'autor'
        db.session.commit()
    assert api.call('POST', '/cursos', dict(nome='X', descricao='x', formato_aula='EAD')).status_code == 403
    with app.app_context():
        db.session.delete(db.session.get(Usuario, 1))
        db.session.commit()
    assert api.call('GET', '/usuarios/me').status_code == 401
    assert api.call('GET', '/templates').status_code == 401


@pytest.mark.parametrize('token_name', ['author', 'second', 'outside'])
@pytest.mark.parametrize('method,url,data', [
    ('POST', '/cursos', {}), ('PUT', '/cursos/1', {'nome':'X'}), ('DELETE', '/cursos/1', None),
    ('POST', '/disciplinas', {}), ('DELETE', '/disciplinas/1', None), ('POST', '/templates', {}),
    ('PUT', '/usuarios/2/cursos/1', None), ('PATCH', '/usuarios/3/reset-senha', None)])
def test_admin_matrix(api, token_name, method, url, data):
    assert api.call(method, url, data, getattr(api, token_name)).status_code == 403


def test_catalog_crud_conflicts_and_absent(api):
    course = api.ok('POST', '/cursos', dict(nome='Outro', descricao='EAD', formato_aula='EAD'), status=201)['id']
    api.ok('PATCH', f'/cursos/{course}', {'formato_aula':'semi-presencial'})
    api.ok('GET', f'/cursos/{course}', token=api.outside)
    assert api.call('POST', '/cursos', dict(nome='Outro', descricao='X', formato_aula='EAD')).status_code == 409
    assert api.call('DELETE', f'/cursos/{api.course}').status_code == 409
    assert api.call('DELETE', f'/disciplinas/{api.discipline}').status_code == 409
    api.ok('DELETE', f'/cursos/{course}')
    assert api.call('GET', f'/cursos/{course}').status_code == 404
    assert api.call('POST', '/disciplinas', dict(nome='X', descricao='X', carga_horaria=60, turno='Noturno', curso_id=999)).status_code == 404
    assert api.call('POST', '/disciplinas', dict(nome='Backend', descricao='X', carga_horaria=60, turno='Noturno', curso_id=api.course)).status_code == 409
    api.ok('GET', f'/cursos/{api.course}/disciplinas?per_page=1', token=api.outside)
    free = api.ok('POST', '/disciplinas', dict(nome='Livre', descricao='x', carga_horaria=1, turno='Vespertino', curso_id=api.course), status=201)['id']
    api.ok('PATCH', f'/disciplinas/{free}', dict(nome='Atualizada', carga_horaria=2))
    api.ok('DELETE', f'/disciplinas/{free}')


@pytest.mark.parametrize('url,payload', [
    ('/cursos', dict(nome='X', descricao='X', formato_aula='online')),
    ('/cursos', dict(nome=[], descricao='X', formato_aula='EAD')),
    ('/cursos', dict(nome='X'*151, descricao='X', formato_aula='EAD')),
    ('/disciplinas', dict(nome='X', descricao='X', carga_horaria=True, turno='Noturno', curso_id=1)),
    ('/disciplinas', dict(nome='X', descricao='X', carga_horaria=0, turno='Noturno', curso_id=1)),
    ('/disciplinas', dict(nome='X', descricao='X', carga_horaria=60, turno='Diurno', curso_id=1)),
    ('/disciplinas', dict(nome='X', descricao='X', carga_horaria=60, turno='Noturno', curso_id=True)),
])
def test_bad_catalog(api, url, payload):
    assert api.call('POST', url, payload).status_code == 400


def test_json_transport(api, client):
    for url in ['/auth/login', '/usuarios', '/cursos', '/disciplinas', '/questoes', '/avaliacoes', '/templates']:
        assert client.post(PREFIX + url, data='{', content_type='application/json', headers=headers(api.admin)).status_code == 400
        assert client.post(PREFIX + url, json=[], headers=headers(api.admin)).status_code == 400
        assert client.post(PREFIX + url, data='x', content_type='text/plain', headers=headers(api.admin)).status_code == 415
        assert client.post(PREFIX + url, data='null', content_type='application/json', headers=headers(api.admin)).status_code == 400


def test_links_batch_atomic_idempotent_paginated(api):
    c2 = api.ok('POST', '/cursos', dict(nome='Segundo', descricao='x', formato_aula='EAD'), status=201)['id']
    api.ok('PUT', '/usuarios/2/cursos', {'ids':[api.course, c2]})
    api.ok('PUT', f'/usuarios/2/cursos/{api.course}')
    result = api.ok('GET', '/usuarios/2/cursos?per_page=1', token=api.author)
    assert result['paginacao']['total_itens'] == 2 and len(result['dados']) == 1
    assert api.call('PUT', '/usuarios/4/cursos', {'ids':[api.course, 999]}).status_code == 404
    assert api.ok('GET', '/usuarios/4/cursos')['paginacao']['total_itens'] == 0
    assert api.call('PUT', '/usuarios/4/cursos', {'ids':[api.course, api.course]}).status_code == 400
    assert api.call('PUT', '/usuarios/4/cursos', {'ids':[True]}).status_code == 400
    assert api.call('GET', '/usuarios/2/disciplinas', token=api.second).status_code == 403
    api.ok('DELETE', '/usuarios/2/cursos', {'ids':[api.course, c2]})
    api.ok('DELETE', f'/usuarios/2/cursos/{c2}')
    # Nenhum vínculo de curso exigido para disciplina.
    assert api.ok('GET', '/usuarios/2/disciplinas', token=api.author)['paginacao']['total_itens'] == 1


@pytest.mark.parametrize('changes', [
    {'tipo':'errado'}, {'nivel_dificuldade':'alta'}, {'autor_id':3}, {'disciplina_id':True},
    {'quantidade_opcoes':True}, {'quantidade_opcoes':3},
    {'opcoes':[]}, {'opcoes':[{'texto':'x','correta':True,'ordem':1}]*2},
    {'opcoes':[{'texto':'','correta':True,'ordem':1},{'texto':'y','correta':False,'ordem':2}]},
    {'opcoes':[{'texto':'x','correta':False,'ordem':1},{'texto':'y','correta':False,'ordem':2}]},
    {'opcoes':[{'texto':'x','correta':True,'ordem':1},{'texto':'y','correta':True,'ordem':2}]},
    {'opcoes':[{'texto':'x','correta':1,'ordem':1},{'texto':'y','correta':False,'ordem':2}]},
])
def test_invalid_question(api, changes):
    data = deepcopy(api.mc_payload)
    data.update(changes)
    assert api.call('POST', '/questoes', data, api.author).status_code == 400


def test_question_permissions_and_state(api):
    for token in [api.admin, api.outside]:
        assert api.call('POST', '/questoes', api.open_payload, token).status_code == 403
        assert api.call('GET', f'/questoes?disciplina_id={api.discipline}', token=token).status_code == 403
    assert api.ok('GET', f'/questoes?disciplina_id={api.discipline}', token=api.author)['paginacao']['total_itens'] == 2
    assert api.call('PATCH', f'/questoes/{api.q1}', {'descricao':'x'}, api.second).status_code == 403
    assert api.call('DELETE', f'/questoes/{api.q1}', token=api.second).status_code == 403
    assert api.call('PATCH', f'/questoes/{api.q2}', {'tipo':'aberta'}, api.second).status_code == 400
    result = api.ok('PATCH', f'/questoes/{api.q2}', {'tipo':'aberta', 'opcoes':[], 'quantidade_opcoes':None}, api.second)
    assert result['opcoes'] == [] and result['quantidade_opcoes'] is None
    api.ok('PATCH', f'/questoes/{api.q2}', api.mc_payload, api.second)
    api.ok('PATCH', f'/questoes/{api.q2}', {'opcoes':list(reversed(api.mc_payload['opcoes']))}, api.second)
    api.ok('PATCH', f'/questoes/{api.q1}', {'descricao':'Alteração admin'})
    api.ok('DELETE', f'/questoes/{api.q1}')


def test_evaluation_visibility_and_used_question(api):
    id = create_evaluation(api)
    for token in [api.second, api.outside]:
        for suffix in ['', '/questoes']:
            assert api.call('GET', f'/avaliacoes/{id}{suffix}', token=token).status_code == 404
        assert api.call('PATCH', f'/avaliacoes/{id}', {'docente':'x'}, token).status_code == 404
        assert api.call('DELETE', f'/avaliacoes/{id}', token=token).status_code == 404
        for query in ['', '?autor_id=2', f'?disciplina_id={api.discipline}&autor_id=2']:
            assert api.ok('GET', '/avaliacoes'+query, token=token)['paginacao']['total_itens'] == 0
    assert api.ok('GET', '/avaliacoes?autor_id=3', token=api.author)['dados'] == []
    assert api.ok('GET', '/avaliacoes?autor_id=2')['paginacao']['total_itens'] == 1
    assert api.call('DELETE', f'/questoes/{api.q1}', token=api.author).status_code == 409
    assert api.call('PATCH', f'/questoes/{api.q2}', {'tipo':'aberta', 'opcoes':[], 'quantidade_opcoes':None}, api.second).status_code == 409
    api.ok('PATCH', f'/questoes/{api.q2}', {'descricao':'Pode melhorar texto mesmo usada.'}, api.second)
    assert api.call('DELETE', '/usuarios/2').status_code == 409
    api.ok('DELETE', f'/avaliacoes/{id}', token=api.author)
    api.ok('DELETE', f'/questoes/{api.q1}', token=api.author)
    assert len(api.ok('GET', f'/questoes?disciplina_id={api.discipline}', token=api.second)['dados']) == 1


@pytest.mark.parametrize('kind', TIPOS_AVALIACAO)
def test_all_evaluation_types(api, kind):
    data = deepcopy(api.evaluation)
    data['tipo'] = kind
    result = api.ok('POST', '/avaliacoes', data, api.author, 201)
    assert result['tipo'] == kind and result['valor'] == '10.00' and result['data_elaboracao']


@pytest.mark.parametrize('changes,status', [
    ({'tipo':'AV3'}, 400), ({'valor':True}, 400), ({'valor':'NaN'}, 400), ({'valor':'1.001'}, 400),
    ({'valor':'0'},400), ({'valor':'1000'},400), ({'qtd_abertas':True},400), ({'qtd_abertas':-1},400),
    ({'qtd_abertas':0},400), ({'autor_id':3},400), ({'data_avaliacao':'2026-02-30'},400),
    ({'data_avaliacao':'20261129'},400), ({'questoes':[]},400), ({'questoes':None},400), ({'curso_id':999},404)
])
def test_invalid_evaluation_atomic(api, changes, status):
    data = deepcopy(api.evaluation)
    data.update(changes)
    assert api.call('POST', '/avaliacoes', data, api.author).status_code == status
    assert api.ok('GET', '/avaliacoes')['paginacao']['total_itens'] == 0


@pytest.mark.parametrize('mutation', ['duplicate_id', 'duplicate_order', 'sum', 'boolean_order', 'negative', 'missing'])
def test_association_validation(api, mutation):
    data = deepcopy(api.evaluation)
    if mutation == 'duplicate_id': data['questoes'][1]['questao_id'] = api.q1
    if mutation == 'duplicate_order': data['questoes'][1]['ordem'] = 1
    if mutation == 'sum': data['questoes'][1]['valor_questao'] = '1.00'
    if mutation == 'boolean_order': data['questoes'][1]['ordem'] = True
    if mutation == 'negative': data['questoes'][1]['valor_questao'] = '-1'
    if mutation == 'missing': data['questoes'][1]['questao_id'] = 999
    assert api.call('POST', '/avaliacoes', data, api.author).status_code == (404 if mutation == 'missing' else 400)
    assert api.ok('GET', '/avaliacoes')['dados'] == []


def test_reordering_and_atomic_joint_edit(api, app, monkeypatch):
    id = create_evaluation(api)
    data = deepcopy(api.evaluation)
    data['questoes'][0]['ordem'], data['questoes'][1]['ordem'] = 2, 1
    api.ok('PUT', f'/avaliacoes/{id}/questoes', {'questoes':data['questoes']}, api.author)
    assert api.ok('GET', f'/avaliacoes/{id}/questoes', token=api.author)['dados'][0]['questao_id'] == api.q2
    data['valor'] = '12.00'
    data['questoes'][0]['valor_questao'] = '8.00'
    api.ok('PATCH', f'/avaliacoes/{id}', data, api.author)
    assert api.call('PATCH', f'/avaliacoes/{id}', {'valor':'99.00'}, api.author).status_code == 400
    assert api.ok('GET', f'/avaliacoes/{id}', token=api.author)['valor'] == '12.00'
    with app.app_context():
        engine = db.engine
        def fail_insert(conn, cursor, statement, parameters, context, executemany):
            if statement.lower().startswith('insert into avaliacao_questoes'):
                raise IntegrityError(statement, parameters, Exception('falha simulada'))
        event.listen(engine, 'before_cursor_execute', fail_insert)
        try:
            assert api.call('PUT', f'/avaliacoes/{id}/questoes', {'questoes':data['questoes']}, api.author).status_code == 409
        finally:
            event.remove(engine, 'before_cursor_execute', fail_insert)
    assert api.ok('GET', f'/avaliacoes/{id}/questoes', token=api.author)['paginacao']['total_itens'] == 2


def test_discipline_course_coherence(api):
    id = create_evaluation(api)
    course = api.ok('POST', '/cursos', dict(nome='Outro', descricao='X', formato_aula='EAD'), status=201)['id']
    assert api.call('PATCH', f'/avaliacoes/{id}', {'curso_id':course}, api.author).status_code == 400
    assert api.call('PATCH', f'/disciplinas/{api.discipline}', {'curso_id':course}).status_code == 409
    discipline = api.ok('POST', '/disciplinas', dict(nome='Outra', descricao='X', carga_horaria=60, turno='Noturno', curso_id=course), status=201)['id']
    assert api.call('PATCH', f'/questoes/{api.q1}', {'disciplina_id':discipline}, api.author).status_code == 403
    api.ok('PUT', f'/usuarios/2/disciplinas/{discipline}')
    assert api.call('PATCH', f'/questoes/{api.q1}', {'disciplina_id':discipline}, api.author).status_code == 409
    assert api.call('PATCH', f'/avaliacoes/{id}', {'curso_id':course,'disciplina_id':discipline}, api.author).status_code == 400


def test_creation_evaluation_permissions(api):
    assert api.call('POST', '/avaliacoes', api.evaluation).status_code == 403
    assert api.call('POST', '/avaliacoes', api.evaluation, api.outside).status_code == 403


@pytest.mark.parametrize('filename', ['../x.html', '/tmp/x.html', 'a/b.html', 'a\\b.html', '..html', 'x.pdf', True])
def test_template_traversal(api, filename):
    data = dict(nome='X', nome_arquivo=filename, conteudo=(ROOT/'templates_avaliacao/modelo_compacto.html').read_text())
    assert api.call('POST', '/templates', data).status_code == 400


@pytest.mark.parametrize('injection', ['<script>alert(1)</script>', '<p><img src="file:///etc/passwd"/></p>', '<p>{{config}}</p>', '<p>{% include "x" %}</p>', '<p style="color:red">x</p>', '<p>{{curso.__class__}}</p>'])
def test_template_injection(api, injection):
    data = dict(nome='X', nome_arquivo='x.html', conteudo=(ROOT/'templates_avaliacao/modelo_compacto.html').read_text()+injection)
    assert api.call('POST', '/templates', data).status_code == 400


def test_template_lifecycle_and_rollback(api, app, monkeypatch):
    id = create_template(api)
    api.ok('GET', f'/templates/{id}', token=api.author)
    content = (ROOT/'templates_avaliacao/modelo_compacto.html').read_text()
    api.ok('PATCH', f'/templates/{id}', dict(nome='Novo', nome_arquivo='renomeado.html', conteudo=content))
    directory = Path(app.config['TEMPLATE_DIR'])
    assert not (directory/'modelo_institucional.html').exists()
    assert (directory/'renomeado.html').read_text() == content.strip()
    def fail_commit():
        raise IntegrityError('COMMIT', {}, Exception('falha simulada'))
    with monkeypatch.context() as patch:
        patch.setattr(db.session, 'commit', fail_commit)
        assert api.call('PATCH', f'/templates/{id}', dict(conteudo=content.replace('Nome:', 'Estudante:'))).status_code == 409
    assert (directory/'renomeado.html').read_text() == content.strip()
    assert api.call('POST', '/templates', dict(nome='Novo', nome_arquivo='outro.html', conteudo=content)).status_code == 409
    api.ok('DELETE', f'/templates/{id}')
    assert not (directory/'renomeado.html').exists()


def test_pdf_real_selected_template_permissions_accents_multipage(api, app):
    id = create_evaluation(api)
    templates = [create_template(api, name) for name in ['modelo_institucional.html','modelo_compacto.html']]
    api.ok('PATCH', f'/questoes/{api.q1}', {'descricao': ('Ação, avaliação e programação: explique os vínculos. ' * 200)}, api.author)
    extracted = []
    evidence_dir = ROOT/'docs/evidencias'
    evidence_dir.mkdir(exist_ok=True)
    for number, template in enumerate(templates):
        response = api.ok('POST', f'/avaliacoes/{id}/pdf', {'template_id':template}, api.author)
        assert response['mime'] == 'application/pdf'
        raw = base64.b64decode(response['conteudo_base64'], validate=True)
        assert raw.startswith(b'%PDF-')
        reader = PdfReader(BytesIO(raw))
        assert len(reader.pages) >= 2
        value = '\n'.join(page.extract_text() for page in reader.pages)
        assert 'Ação' in value and 'Docente João' in value and '(a) POST' in value
        assert 'correta' not in value.lower() and 'gabarito' not in value.lower()
        assert '6.00 pontos' in value and '4.00 pontos' in value
        extracted.append(value)
        (evidence_dir/f'prova_{number+1}.pdf').write_bytes(raw)
    assert 'Instruções' in extracted[0] and 'Instruções' not in extracted[1]
    assert api.call('POST', f'/avaliacoes/{id}/pdf', {'template_id':templates[0]}).status_code == 403
    assert api.call('POST', f'/avaliacoes/{id}/pdf', {'template_id':templates[0]}, api.second).status_code == 404


def test_pagination_executes_limit_in_sql(api, app):
    create_evaluation(api)
    create_template(api)
    with app.app_context():
        statements = []
        def record(conn, cursor, statement, parameters, context, executemany):
            statements.append(statement.upper())
        event.listen(db.engine, 'before_cursor_execute', record)
        try:
            for url, token in [('/cursos',api.author),('/disciplinas',api.outside),('/usuarios',api.admin),
                               (f'/questoes?disciplina_id={api.discipline}',api.author),('/avaliacoes',api.author),('/templates',api.author),
                               ('/usuarios/2/disciplinas',api.author),('/avaliacoes/1/questoes',api.author)]:
                statements.clear()
                api.ok('GET', url + ('&' if '?' in url else '?') + 'per_page=1', token=token)
                assert any('LIMIT' in sql and 'ORDER BY' in sql and ('OFFSET' in sql or db.engine.dialect.name == 'mysql') for sql in statements), url
        finally:
            event.remove(db.engine, 'before_cursor_execute', record)
    assert api.call('GET', '/cursos?page=zero').status_code == 400
    assert api.ok('GET', '/cursos?per_page=999')['paginacao']['por_pagina'] == 100


def test_eval_admin_edit_and_complete_rollback_after_insert_failure(api, app):
    id = create_evaluation(api)
    api.ok('PATCH', f'/avaliacoes/{id}', {'docente':'Docente alterado pelo admin'})
    with app.app_context():
        def fail(conn, cursor, statement, parameters, context, executemany):
            if statement.lower().startswith('insert into avaliacao_questoes'):
                raise IntegrityError(statement, parameters, Exception('falha simulada após inserir avaliação'))
        event.listen(db.engine, 'before_cursor_execute', fail)
        try:
            assert api.call('POST', '/avaliacoes', api.evaluation, api.author).status_code == 409
        finally:
            event.remove(db.engine, 'before_cursor_execute', fail)
    assert api.ok('GET', '/avaliacoes')['paginacao']['total_itens'] == 1


def test_template_create_and_delete_commit_failure(api, app, monkeypatch):
    content = (ROOT/'templates_avaliacao/modelo_compacto.html').read_text()
    def fail_commit():
        raise IntegrityError('COMMIT', {}, Exception('falha simulada'))
    with monkeypatch.context() as patch:
        patch.setattr(db.session, 'commit', fail_commit)
        assert api.call('POST', '/templates', dict(nome='x', nome_arquivo='x.html', conteudo=content)).status_code == 409
    assert not (Path(app.config['TEMPLATE_DIR'])/'x.html').exists()
    assert api.ok('GET', '/templates')['paginacao']['total_itens'] == 0
    id = create_template(api)
    with monkeypatch.context() as patch:
        patch.setattr(db.session, 'commit', fail_commit)
        assert api.call('DELETE', f'/templates/{id}').status_code == 409
    assert api.ok('GET', f'/templates/{id}')['id'] == id
    assert (Path(app.config['TEMPLATE_DIR'])/'modelo_institucional.html').exists()


def test_question_replacement_integrity_failure_restores_options(api, app):
    with app.app_context():
        def fail(conn, cursor, statement, parameters, context, executemany):
            if statement.lower().startswith('insert into opcoes_questao'):
                raise IntegrityError(statement, parameters, Exception('falha simulada'))
        event.listen(db.engine, 'before_cursor_execute', fail)
        try:
            changed = deepcopy(api.mc_payload['opcoes'])
            changed[0]['texto'] = 'Não deve persistir'
            assert api.call('PATCH', f'/questoes/{api.q2}', {'opcoes':changed}, api.second).status_code == 409
        finally:
            event.remove(db.engine, 'before_cursor_execute', fail)
    result = api.ok('GET', f'/questoes?disciplina_id={api.discipline}', token=api.author)
    assert result['dados'][1]['opcoes'][0]['texto'] == 'POST'


@pytest.mark.parametrize('changes', [{'data_elaboracao':None},{'qtd_abertas':None},{'valor':False},{'questoes':[{'questao_id':True,'valor_questao':'10','ordem':1}]}])
def test_null_boolean_evaluation(api, changes):
    data = deepcopy(api.evaluation)
    data.update(changes)
    assert api.call('POST', '/avaliacoes', data, api.author).status_code == 400


def test_only_user_links_block_deletion(api):
    course = api.ok('POST', '/cursos', dict(nome='Só vínculo', descricao='x', formato_aula='presencial'), status=201)['id']
    api.ok('PUT', f'/usuarios/2/cursos/{course}')
    assert api.call('DELETE', f'/cursos/{course}').status_code == 409
    api.ok('DELETE', f'/usuarios/2/cursos/{course}')
    disc = api.ok('POST', '/disciplinas', dict(nome='Só vínculo', descricao='x', curso_id=course, carga_horaria=1, turno='Noturno'), status=201)['id']
    api.ok('PUT', f'/usuarios/2/disciplinas/{disc}')
    assert api.call('DELETE', f'/disciplinas/{disc}').status_code == 409
    api.ok('DELETE', f'/usuarios/2/disciplinas/{disc}')
    api.ok('DELETE', f'/disciplinas/{disc}')
    api.ok('DELETE', f'/cursos/{course}')


def test_invalid_jwt_identities_and_pagination_bounds(client, app, admin_token):
    from flask_jwt_extended import create_access_token
    from datetime import timedelta
    with app.app_context():
        for identity in ['²', '9'*5000, '0', '-1', '99999999999']:
            token = create_access_token(identity=identity)
            assert client.get(PREFIX+'/usuarios/me', headers=headers(token)).status_code == 401
        expired = create_access_token(identity='1', expires_delta=timedelta(seconds=-1))
    assert client.get(PREFIX+'/cursos', headers=headers(expired)).status_code == 401
    assert client.get(PREFIX+'/cursos', headers=headers('invalid')).status_code == 401
    assert client.get(PREFIX+'/cursos?page='+'9'*5000, headers=headers(admin_token)).status_code == 400
