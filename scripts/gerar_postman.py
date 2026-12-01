"""Gera coleção de demonstração com variáveis, validações e exemplos de erros."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
items = []
current = None


def folder(name):
    global current
    current = {'name':name, 'item':[]}
    items.append(current)


def add(name, method, path, data=None, token='token_admin', status=200, save=None, extra=None, description=''):
    request = {'method':method, 'header':[], 'url':'{{base_url}}'+path, 'description':description}
    if token:
        request['auth'] = {'type':'bearer','bearer':[{'key':'token','value':'{{'+token+'}}','type':'string'}]}
    else:
        request['auth'] = {'type':'noauth'}
    if data is not None:
        request['header'].append({'key':'Content-Type','value':'application/json'})
        request['body'] = {'mode':'raw','raw':json.dumps(data,ensure_ascii=False,indent=2),'options':{'raw':{'language':'json'}}}
    code = [f'pm.test("HTTP {status}", () => pm.response.to.have.status({status}));', 'const body = pm.response.json();']
    if save:
        for variable, field in save.items():
            code.append(f'if (pm.response.code < 300) pm.collectionVariables.set("{variable}", body.{field});')
    if extra:
        code.extend(extra)
    entry = {'name':name, 'request':request, 'event':[{'listen':'test','script':{'type':'text/javascript','exec':code}}]}
    if status >= 400:
        entry['response'] = [{'name':f'Exemplo {status}', 'originalRequest':request, 'status':{400:'Bad Request',401:'Unauthorized',403:'Forbidden',404:'Not Found',409:'Conflict'}[status], 'code':status, 'header':[{'key':'Content-Type','value':'application/json'}], 'body':json.dumps({'erro':description or name},ensure_ascii=False)}]
    current['item'].append(entry)
    return entry


folder('01 — Login e regressão TDE1')
entry=add('Login admin (inicia rodada)', 'POST','/auth/login', {'email':'admin@tde.local','senha':'Admin@123'}, token=None, save={'token_admin':'token','admin_id':'usuario.id'})
entry['event'].insert(0,{'listen':'prerequest','script':{'type':'text/javascript','exec':['pm.collectionVariables.set("rodada", String(Date.now()));']}})
add('Login autor','POST','/auth/login',{'email':'autor@tde.local','senha':'Autor@123'},token=None,save={'token_autor':'token','autor_id':'usuario.id'})
add('Login segundo autor','POST','/auth/login',{'email':'autor2@tde.local','senha':'Autor2@123'},token=None,save={'token_autor2':'token','autor2_id':'usuario.id'})
add('Sem JWT — 401','GET','/cursos',token=None,status=401,description='Token JWT obrigatório.')
add('Login incorreto — 401','POST','/auth/login',{'email':'admin@tde.local','senha':'incorreta'},token=None,status=401,description='Credenciais inválidas.')
add('Usuários paginados','GET','/usuarios?page=1&per_page=1')
add('Autor não lista usuários — 403','GET','/usuarios',token='token_autor',status=403)
add('Criar usuário para fluxo de senha','POST','/usuarios',{'email':'demo{{rodada}}@tde.local','nome':'Demonstração','tipo':'autor','senha':'Inicial@123'},status=201,save={'usuario_id':'id'})
add('Login novo usuário','POST','/auth/login',{'email':'demo{{rodada}}@tde.local','senha':'Inicial@123'},token=None,save={'token_novo':'token'})
add('Próprios dados','GET','/usuarios/me',token='token_novo')
add('Atualizar próprio nome','PUT','/usuarios/{{usuario_id}}',{'nome':'Nome atualizado'},token='token_novo')
add('Autopromoção bloqueada — 400','PUT','/usuarios/{{usuario_id}}',{'tipo':'admin'},token='token_novo',status=400)
add('Reset pelo admin','PATCH','/usuarios/{{usuario_id}}/reset-senha')
add('Login com senha reset configurada','POST','/auth/login',{'email':'demo{{rodada}}@tde.local','senha':'{{senha_reset}}'},token=None,save={'token_novo':'token'})
add('Trocar própria senha','PATCH','/usuarios/me/senha',{'senha_atual':'{{senha_reset}}','nova_senha':'Alterada@123'},token='token_novo')
add('Login com nova senha','POST','/auth/login',{'email':'demo{{rodada}}@tde.local','senha':'Alterada@123'},token=None,save={'token_novo':'token'})

folder('02 — Cursos, disciplinas e vínculos')
add('Criar curso','POST','/cursos',{'nome':'Curso {{rodada}}','descricao':'Curso de demonstração','formato_aula':'presencial'},status=201,save={'curso_id':'id'})
add('Listar cursos','GET','/cursos?page=1&per_page=2',token='token_autor')
add('Editar curso','PATCH','/cursos/{{curso_id}}',{'formato_aula':'semi-presencial'})
add('Consultar curso','GET','/cursos/{{curso_id}}',token='token_autor')
add('Autor não cria curso — 403','POST','/cursos',{'nome':'X','descricao':'X','formato_aula':'EAD'},token='token_autor',status=403)
add('Criar disciplina','POST','/disciplinas',{'nome':'Backend {{rodada}}','descricao':'APIs','curso_id':'{{curso_id}}','carga_horaria':60,'turno':'Noturno'},status=201,save={'disciplina_id':'id'})
add('Editar disciplina','PUT','/disciplinas/{{disciplina_id}}',{'carga_horaria':80})
add('Disciplinas gerais','GET','/disciplinas?per_page=1',token='token_autor')
add('Disciplinas do curso (filtro)','GET','/disciplinas?curso_id={{curso_id}}',token='token_autor')
add('Disciplinas do curso (rota)','GET','/cursos/{{curso_id}}/disciplinas',token='token_autor')
add('Vincular autor ao curso','PUT','/usuarios/{{autor_id}}/cursos/{{curso_id}}')
add('Repetir vínculo idempotente','PUT','/usuarios/{{autor_id}}/cursos/{{curso_id}}')
add('Vincular autor à disciplina','PUT','/usuarios/{{autor_id}}/disciplinas/{{disciplina_id}}')
add('Vincular segundo autor em lote','PUT','/usuarios/{{autor2_id}}/disciplinas',{'ids':['{{disciplina_id}}']})
add('Próprios cursos paginados','GET','/usuarios/{{autor_id}}/cursos?per_page=1',token='token_autor')
add('Próprias disciplinas paginadas','GET','/usuarios/{{autor_id}}/disciplinas?per_page=1',token='token_autor')
add('Curso com dependentes — 409','DELETE','/cursos/{{curso_id}}',status=409)
add('Disciplina vinculada — 409','DELETE','/disciplinas/{{disciplina_id}}',status=409)

folder('03 — Questões')
add('Criar aberta','POST','/questoes',{'tipo':'aberta','nivel_dificuldade':'media','descricao':'Explique autenticação, autorização e transações.','disciplina_id':'{{disciplina_id}}'},token='token_autor',status=201,save={'aberta_id':'id'})
mc={'tipo':'multipla_escolha','nivel_dificuldade':'facil','descricao':'Qual verbo cria recursos?','disciplina_id':'{{disciplina_id}}','quantidade_opcoes':2,'opcoes':[{'texto':'POST','correta':True,'ordem':1},{'texto':'GET','correta':False,'ordem':2}]}
add('Segundo autor cria múltipla escolha','POST','/questoes',mc,token='token_autor2',status=201,save={'multipla_id':'id'})
add('Listar por disciplina','GET','/questoes?disciplina_id={{disciplina_id}}&per_page=1',token='token_autor')
add('Listar pela rota aninhada','GET','/disciplinas/{{disciplina_id}}/questoes',token='token_autor2')
add('Admin não vinculado não lista — 403','GET','/questoes?disciplina_id={{disciplina_id}}',status=403)
add('Editar questão própria','PATCH','/questoes/{{aberta_id}}',{'nivel_dificuldade':'dificil'},token='token_autor')
add('Segundo autor não edita — 403','PATCH','/questoes/{{aberta_id}}',{'descricao':'Terceiro'},token='token_autor2',status=403)
bad=dict(mc,quantidade_opcoes=3)
add('Quantidade incompatível — 400','POST','/questoes',bad,token='token_autor',status=400)

folder('04 — Avaliações e associações atômicas')
associations=[{'questao_id':'{{multipla_id}}','valor_questao':'4.00','ordem':1},{'questao_id':'{{aberta_id}}','valor_questao':'6.00','ordem':2}]
evaluation={'curso_id':'{{curso_id}}','disciplina_id':'{{disciplina_id}}','semestre':'2026.2','docente':'Professor João','data_avaliacao':'2026-11-29','tipo':'AV2','valor':'10.00','qtd_multipla_escolha':1,'qtd_abertas':1,'questoes':associations}
add('Criar avaliação com lista completa','POST','/avaliacoes',evaluation,token='token_autor',status=201,save={'avaliacao_id':'id'})
add('Admin lista geral','GET','/avaliacoes?per_page=1')
add('Admin filtra disciplina','GET','/avaliacoes?disciplina_id={{disciplina_id}}')
add('Admin filtra autor','GET','/avaliacoes?autor_id={{autor_id}}')
add('Admin filtra disciplina e autor','GET','/avaliacoes?disciplina_id={{disciplina_id}}&autor_id={{autor_id}}')
add('Autor lista próprias','GET','/avaliacoes?disciplina_id={{disciplina_id}}',token='token_autor')
add('Outro autor não obtém dados nem total','GET','/avaliacoes?autor_id={{autor_id}}&disciplina_id={{disciplina_id}}',token='token_autor2',extra=['pm.test("Total de terceiros é zero", () => pm.expect(body.paginacao.total_itens).to.eql(0));'])
add('Consultar avaliação própria','GET','/avaliacoes/{{avaliacao_id}}',token='token_autor')
add('Outro autor não consulta ID — 404','GET','/avaliacoes/{{avaliacao_id}}',token='token_autor2',status=404)
add('Listar vínculos paginados','GET','/avaliacoes/{{avaliacao_id}}/questoes?per_page=1',token='token_autor')
reordered=[dict(associations[0],ordem=2),dict(associations[1],ordem=1)]
add('Substituir e reordenar sem colisão','PUT','/avaliacoes/{{avaliacao_id}}/questoes',{'questoes':reordered},token='token_autor')
add('Editar total e questões juntos','PATCH','/avaliacoes/{{avaliacao_id}}',{'valor':'12.00','questoes':[dict(reordered[0],valor_questao='5.00'),dict(reordered[1],valor_questao='7.00')]},token='token_autor')
add('Admin altera cabeçalho','PATCH','/avaliacoes/{{avaliacao_id}}',{'docente':'Professor João Atualizado'})
add('Soma divergente — 400 e rollback','PATCH','/avaliacoes/{{avaliacao_id}}',{'valor':'20.00'},token='token_autor',status=400)
add('Questão usada não pode excluir — 409','DELETE','/questoes/{{aberta_id}}',token='token_autor',status=409)
add('Autor com conteúdo não pode excluir — 409','DELETE','/usuarios/{{autor_id}}',status=409)

folder('05 — Templates e PDF')
for name, variable in [('modelo_institucional.html','template_id'),('modelo_compacto.html','template2_id')]:
    content=(ROOT/'templates_avaliacao'/name).read_text()
    filename=name.replace('.html','_{{rodada}}.html')
    add('Cadastrar '+name,'POST','/templates',{'nome':name+' {{rodada}}','nome_arquivo':filename,'conteudo':content},status=201,save={variable:'id'})
add('Listar templates paginados','GET','/templates?per_page=1',token='token_autor')
add('Consultar conteúdo','GET','/templates/{{template_id}}',token='token_autor')
add('Editar nome e conteúdo do template','PATCH','/templates/{{template_id}}',{'nome':'Institucional atualizado {{rodada}}','conteudo':(ROOT/'templates_avaliacao/modelo_institucional.html').read_text().replace('Leia com atenção.', 'Leia todas as instruções com atenção.')})
add('Traversal bloqueado — 400','POST','/templates',{'nome':'Invasão','nome_arquivo':'../fora.html','conteudo':'x'},status=400)
for variable in ['template_id','template2_id']:
    add('Gerar PDF — '+variable,'POST','/avaliacoes/{{avaliacao_id}}/pdf',{'template_id':'{{'+variable+'}}'},token='token_autor',extra=[
        'pm.test("MIME PDF", () => pm.expect(body.mime).to.eql("application/pdf"));',
        'const bytes = Uint8Array.from(atob(body.conteudo_base64), c => c.charCodeAt(0));',
        'pm.test("PDF decodificado", () => pm.expect(String.fromCharCode(...bytes.slice(0,5))).to.eql("%PDF-"));',
        'pm.collectionVariables.set("pdf_base64", body.conteudo_base64);'
    ],description='Save Response → Save to a file: resposta.json. Execute python scripts/decodificar_pdf.py resposta.json prova.pdf. O script de teste decodifica base64 e verifica %PDF-.')
add('Admin não gera prova de autor — 403','POST','/avaliacoes/{{avaliacao_id}}/pdf',{'template_id':'{{template_id}}'},status=403)

folder('06 — Remoções e token de usuário excluído')
add('Remover avaliação','DELETE','/avaliacoes/{{avaliacao_id}}',token='token_autor')
add('Questões permanecem após excluir avaliação','GET','/questoes?disciplina_id={{disciplina_id}}',token='token_autor',extra=['pm.test("Questões preservadas", () => pm.expect(body.paginacao.total_itens).to.eql(2));'])
add('Remover questão aberta','DELETE','/questoes/{{aberta_id}}',token='token_autor')
add('Remover múltipla escolha','DELETE','/questoes/{{multipla_id}}',token='token_autor2')
add('Remover vínculo de disciplina unitário','DELETE','/usuarios/{{autor_id}}/disciplinas/{{disciplina_id}}')
add('Remover vínculo de disciplina por lote','DELETE','/usuarios/{{autor2_id}}/disciplinas',{'ids':['{{disciplina_id}}']})
add('Remover vínculo de curso','DELETE','/usuarios/{{autor_id}}/cursos/{{curso_id}}')
add('Remover disciplina sem dependentes','DELETE','/disciplinas/{{disciplina_id}}')
add('Remover curso sem dependentes','DELETE','/cursos/{{curso_id}}')
add('Remover primeiro template','DELETE','/templates/{{template_id}}')
add('Remover segundo template','DELETE','/templates/{{template2_id}}')
add('Remover usuário de demonstração criado na rodada','DELETE','/usuarios/{{usuario_id}}')
add('Token de usuário removido — 401','GET','/usuarios/me',token='token_novo',status=401)

# IDs em JSON precisam ser números após substituição de variáveis do Postman.
for group in items:
    for item in group['item']:
        request=item['request']
        if 'body' in request:
            raw=request['body']['raw']
            for variable in ['curso_id','disciplina_id','aberta_id','multipla_id','template_id','template2_id']:
                raw=raw.replace('"{{'+variable+'}}"','{{'+variable+'}}')
            request['body']['raw']=raw

variables={'base_url':'http://127.0.0.1:5000/api/v1','senha_reset':'Trocar@123','rodada':'',**{name:'' for name in ['token_admin','token_autor','token_autor2','token_novo','admin_id','autor_id','autor2_id','usuario_id','curso_id','disciplina_id','aberta_id','multipla_id','avaliacao_id','template_id','template2_id','pdf_base64']}}
collection={'info':{'name':'Gestão de Avaliações — TDE2 e AV2','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json','description':'Execute pastas na ordem em banco de demonstração criado pelo schema. Variáveis salvas automaticamente. Usa apenas senhas demonstrativas, nunca credenciais reais. Ajuste senha_reset para DEFAULT_RESET_PASSWORD. Rodada cria nomes únicos e remove seus recursos no final. PDF: salve a resposta JSON e rode scripts/decodificar_pdf.py. Tokens só são populados ao executar localmente.'},'variable':[{'key':key,'value':value,'type':'string'} for key,value in variables.items()],'item':items}
output=ROOT/'postman/TDE2_AV2.postman_collection.json'
output.write_text(json.dumps(collection,ensure_ascii=False,indent=2)+'\n')
print(f'{sum(len(group["item"]) for group in items)} requisições em {output.name}')
