"""Valida o SQL DESTRUTIVO exclusivamente em banco descartável *_test.

TEST_DATABASE_URI=mysql+pymysql://.../gestao_avaliacoes_test ALLOW_TEST_DB_RESET=1 python scripts/validar_mysql.py
Não utiliza .env nem credenciais da aplicação.
"""
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pymysql
from pymysql.constants import CLIENT
from sqlalchemy.engine import make_url
from sqlalchemy import inspect
from app import create_app
from app.extensions import db
from app.models import Usuario, TemplateAvaliacao


def main():
    url = make_url(os.environ['TEST_DATABASE_URI'])
    assert os.environ.get('ALLOW_TEST_DB_RESET') == '1'
    assert re.fullmatch(r'[A-Za-z0-9_]+_test', url.database or ''), 'Somente banco *_test é permitido'
    schema = Path('database/schema.sql').read_text().replace('gestao_avaliacoes', url.database)
    connection = pymysql.connect(host=url.host, port=url.port or 3306, user=url.username,
                                 password=url.password, charset='utf8mb4', client_flag=CLIENT.MULTI_STATEMENTS)
    try:
        with connection.cursor() as cursor:
            cursor.execute(schema)
            while cursor.nextset():
                pass
        connection.commit()
    finally:
        connection.close()
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI=str(url.render_as_string(hide_password=False)),
                          JWT_SECRET_KEY='schema-test-only-key-with-32-bytes', DEFAULT_RESET_PASSWORD='Trocar@123'))
    with app.app_context():
        inspector = inspect(db.engine)
        for table in db.metadata.sorted_tables:
            columns = {column['name']: column for column in inspector.get_columns(table.name)}
            for column in table.columns:
                expected = column.type.compile(dialect=db.engine.dialect)
                actual = columns[column.name]['type'].compile(dialect=db.engine.dialect)
                expected = expected.upper().replace('NUMERIC(', 'DECIMAL(').replace('BOOL', 'TINYINT(1)')
                assert expected == actual.upper(), (table.name, column.name, expected, actual)
            actual_fks = inspector.get_foreign_keys(table.name)
            for foreign in table.foreign_keys:
                match = next(fk for fk in actual_fks if fk['constrained_columns'] == [foreign.parent.name])
                assert match['referred_table'] == foreign.column.table.name
                assert match['options'].get('ondelete', 'RESTRICT') == foreign.ondelete
                assert match['options'].get('onupdate') == foreign.onupdate
        assert db.session.query(Usuario).count() == 3
        client = app.test_client()
        tokens = {}
        for role, password in [('admin','Admin@123'),('autor','Autor@123'),('autor2','Autor2@123')]:
            response = client.post('/api/v1/auth/login', json={'email':role+'@tde.local','senha':password})
            assert response.status_code == 200, response.json
            tokens[role] = {'Authorization':'Bearer '+response.json['token']}
        for path in ['cursos','disciplinas','usuarios','avaliacoes','templates']:
            response = client.get('/api/v1/'+path, headers=tokens['admin'])
            assert response.status_code == 200, response.json
        for template in db.session.scalars(db.select(TemplateAvaliacao)):
            response = client.post('/api/v1/avaliacoes/1/pdf', headers=tokens['autor'], json={'template_id':template.id})
            assert response.status_code == 200, response.json
        assert client.delete('/api/v1/usuarios/2', headers=tokens['admin']).status_code == 409
    print('SQL MySQL: instalação, tipos, UNSIGNED, FKs, hashes de demonstração, listagens e dois PDFs conferidos.')


if __name__ == '__main__':
    main()
