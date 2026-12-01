"""Executa contratos da coleção contra a API real em MySQL *_test já semeado.
Valida HTTP/variáveis via test_client; não substitui o motor JavaScript do Postman.
"""
import json
import os
from pathlib import Path
import re
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy.engine import make_url
from app import create_app


def main():
    uri = os.environ['TEST_DATABASE_URI']
    assert make_url(uri).database.endswith('_test')
    assert os.getenv('ALLOW_TEST_DB_RESET') == '1'
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI=uri,
                          JWT_SECRET_KEY='collection-test-only-key-at-least-32', DEFAULT_RESET_PASSWORD='Trocar@123'))
    collection = json.loads(Path('postman/TDE2_AV2.postman_collection.json').read_text())
    variables = {item['key']:item['value'] for item in collection['variable']}
    variables['rodada'] = str(time.time_ns())
    def substitute(value):
        return re.sub(r'{{([^{}]+)}}', lambda match: str(variables.get(match[1], match[0])), value)
    client = app.test_client()
    count = 0
    for folder in collection['item']:
        for item in folder['item']:
            request=item['request']
            url=substitute(request['url']).removeprefix(variables['base_url'])
            headers={}
            if request['auth']['type'] == 'bearer':
                headers['Authorization']='Bearer '+substitute(request['auth']['bearer'][0]['value'])
            data=json.loads(substitute(request['body']['raw'])) if 'body' in request else None
            response=client.open('/api/v1'+url, method=request['method'], json=data, headers=headers)
            code=item['event'][-1]['script']['exec']
            expected=int(re.search(r'HTTP (\d+)',code[0])[1])
            assert response.status_code == expected, (item['name'], expected, response.status_code, response.json)
            for line in code:
                match=re.search(r'set\("(.*?)", body\.([a-z_.]+)\)', line)
                if match:
                    value=response.json
                    for key in match[2].split('.'):
                        value=value[key]
                    variables[match[1]]=value
            if 'pdf' in url and response.status_code == 200:
                Path('docs/evidencias/resposta_pdf.json').write_text(json.dumps(response.json))
            count+=1
    print(f'{count} requisições da coleção: status HTTP, variáveis e fluxos conferidos contra MySQL.')


if __name__ == '__main__':
    main()
