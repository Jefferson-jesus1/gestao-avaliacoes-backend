# API de Gestão de Avaliações — TDE1, TDE2 e AV2

Backend Python/Flask, SQLAlchemy, JWT e **MySQL/PyMySQL**, sem interface. Implementa usuários e senhas, vínculos, cursos, disciplinas, questões, avaliações com associações atômicas, templates editáveis e PDF real em JSON/base64.

Fontes lidas: os três PDFs em `enuciados/` (grafia da pasta recebida). A lista explícita de 18 funcionalidades de TDE-Backend-2 define o TDE2; a lista final de 12 funcionalidades de backend-AV2 define a AV2. Entrega: **29/11/2026 às 23h59**, apresentação: **01/12/2026** (America/Bahia). Os documentos divergem quanto aos pontos: confirmar composição com o professor; esta entrega não presume soma de notas.

## Instalação

Python 3.11+ e MySQL 8.0.16+ (validado em MySQL 8.4). Use um banco separado para testes.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edite .env: DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD e JWT_SECRET_KEY
python run.py
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Edite .env antes de iniciar
python run.py
```

Gere a chave com `python -c "import secrets; print(secrets.token_hex(64))"`. Nunca distribua `.env`. A API escuta em `http://127.0.0.1:5000/api/v1` (run.py mantém a configuração original de bind em todas as interfaces).

**Instalação limpa somente:** `database/schema.sql` contém DROP TABLE e **apaga dados**. Em banco novo, execute pelo cliente MySQL: `mysql -u root -p < database/schema.sql` (PowerShell: abra `mysql -u root -p` e use `SOURCE C:/caminho/database/schema.sql;`). O nome padrão criado é `gestao_avaliacoes`. Em banco existente, não reaplique esse script: veja `database/migrations/README.md`; nenhuma migração é necessária para o esquema SQL original.

O script inclui usuários exclusivamente demonstrativos:

| Perfil | E-mail | Senha de demonstração |
|---|---|---|
| admin | admin@tde.local | Admin@123 |
| autor vinculado, com conteúdo | autor@tde.local | Autor@123 |
| segundo autor vinculado | autor2@tde.local | Autor2@123 |

Inclui curso/disciplina 1, duas questões, avaliação 1 e templates 1/2. Os arquivos correspondentes estão em `templates_avaliacao/`. Em outra instalação, copie-os para o diretório definido por `TEMPLATE_DIR`. O diretório precisa ser gravável e compartilhado pelos processos da API; há lock entre processos para alterações de templates.

## Utilização

Faça `POST /api/v1/auth/login` com `{"email":"autor@tde.local","senha":"Autor@123"}`. Envie `Authorization: Bearer <token>` nas demais operações. Perfil e existência do usuário são consultados no banco em cada requisição. O token de usuário excluído retorna 401.

Todos os corpos são objetos JSON. Criação: 201; leitura/alteração/exclusão com mensagem: 200; validação: 400; autenticação: 401; permissão: 403; ausência: 404; conflito: 409; mídia: 415. Para avaliações de terceiros, o autor recebe 404 para não revelar existência. Tokens inválidos agora retornam 401 (antes 422).

Listagens usam `page`/`per_page` (padrão 1/10, máximo 100) e retornam `dados` e `paginacao`, preservando o TDE1. Todas usam LIMIT/OFFSET e ordenação por ID (associações de avaliação: ordem/ID). Filtros e visibilidade entram no SQL antes da contagem/paginação. Alternativas são parte limitada da questão (até 20), não uma listagem geral independente.

Exemplos completos, campos e filtros: [docs/endpoints.md](docs/endpoints.md). Importe `postman/TDE2_AV2.postman_collection.json`; contém login dos dois perfis, fluxos de criação/edição/remoção, erros esperados e geração dos dois PDFs. A coleção TDE1 recebida foi preservada.

### PDF

`POST /api/v1/avaliacoes/1/pdf` com `{"template_id":1}` e token do autor da avaliação retorna:

```json
{"nome":"avaliacao_1.pdf","mime":"application/pdf","conteudo_base64":"JVBERi0..."}
```

Salve a resposta em `resposta.json` e execute:

```bash
python scripts/decodificar_pdf.py resposta.json prova.pdf
```

PDF em base64 resolve o requisito de transporte exclusivamente JSON. Não há download público nem gabarito na prova. Veja formato seguro dos templates em [docs/templates.md](docs/templates.md) e os dois modelos renderizados em [docs/evidencias](docs/evidencias).

## Verificação

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -o addopts="" -q
python scripts/renderizar_pdfs.py
```

Validação executada: **138 testes passaram no SQLite e 138 no MySQL 8.4**, além dos contratos de 80 requisições da coleção e da conferência do SQL de instalação. SQLite em memória com FKs habilitadas é usado por padrão. Para repetir no MySQL **descartável**, veja [docs/validacao.md](docs/validacao.md). `TEST_DATABASE_URI` exige banco com sufixo `_test` e `ALLOW_TEST_DB_RESET=1`: os testes criam e apagam suas tabelas. Nunca use banco da equipe. Dependências exatas utilizadas estão em `requirements-lock.txt` (ambiente de validação macOS/Python 3.14; a instalação normal usa requirements.txt).

## Organização e entrega

`routes` registra URLs, `controllers` adapta HTTP, `services` aplica regras e coordena transações, `repositories` executa consultas/persistência e `models` descreve entidades/relacionamentos. Os nomes diferem da nomenclatura do professor, preservando a separação solicitada: [arquitetura](docs/arquitetura.md).

Consulte [matriz](docs/matriz_requisitos.md), [checklist TDE2](docs/checklist_tde2.md), [checklist AV2](docs/checklist_av2.md), [roteiro](docs/roteiro_apresentacao.md) e [progresso](docs/progresso.md). Decisões técnicas adicionais estão identificadas na matriz.

Gere o pacote com `python scripts/empacotar.py`: `dist/gestao_avaliacoes_TDE2_AV2.zip`. O empacotamento exclui venv, cache, .env, arquivos de sistema e o próprio dist. Nada é publicado/enviado automaticamente.
