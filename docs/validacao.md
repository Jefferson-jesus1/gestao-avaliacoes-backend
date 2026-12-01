# Validação executada

Data: 15/11/2026, America/Bahia. Ambiente: macOS ARM64, Python 3.14. Versões exatas em requirements-lock.txt. Banco oficial continua MySQL/PyMySQL.

## Resultados

| Verificação realmente executada | Resultado / evidência |
|---|---|
| Antes de editar: python3 -m pytest -q | Não executou; pytest ausente no Python do sistema |
| Suíte original após instalar ambiente isolado | 21 testes passaram; antes de alterações de implementação |
| Suíte ampliada final, SQLite em memória com PRAGMA foreign_keys=ON | 138 passaram em 20,69 s; evidencias/testes_sqlite.txt |
| Mesma suíte em MySQL 8.4 descartável | 138 passaram em 42,32 s; evidencias/testes_mysql.txt |
| SQL de instalação em MySQL descartável e equivalência com ORM | Passou: evidencias/schema_mysql.txt |
| Oitenta requisições da coleção, contra API/MySQL | Passaram: evidencias/colecao_mysql.txt |
| PDF de dois templates com texto longo | Assinatura %PDF-, três páginas cada, texto/acentos/pontos/alternativas e ausência de gabarito verificados por pypdf |
| Renderização dos PDFs | Todas as páginas convertidas para PNG por PyMuPDF; páginas inicial/final inspecionadas visualmente; institucional e compacto distintos, sem corte observado |
| Decodificação de resposta JSON real da coleção | scripts/decodificar_pdf.py executado; prova_colecao.pdf gerado |
| Pacote extraído em pasta temporária | 138 testes passaram em 21,29 s; evidencias/testes_zip.txt. CRC conferido; sem .env, venv, caches ou arquivos de sistema |

A execução em MySQL revelou um problema de isolamento na fixture original, que mantinha app_context/sessão durante todos os requests. A fixture agora encerra o contexto de preparação antes de entregar o cliente, refletindo sessões reais por requisição. O teste de SQL aceita tanto LIMIT/OFFSET quanto a sintaxe LIMIT offset, quantidade do MySQL.

Testes injetam falha após inserção da avaliação, durante substituição de vínculos e de alternativas, e no commit de criação/edição/exclusão de template. Verificam rollback e preservação do estado anterior. Autorização e contagem são testadas com admin, autor vinculado, segundo autor e autor sem vínculo; usuário removido, perfil alterado, token inválido e expirado também são cobertos.

## Reprodução no MySQL de teste

Instale requirements-dev.txt. Requer Docker disponível. Os comandos abaixo criam um serviço isolado; a senha é exclusivamente para demonstração local. A porta 33079 evita o MySQL usual da equipe. Não reaproveite banco real com sufixo `_test`: os testes apagam suas tabelas quando ALLOW_TEST_DB_RESET=1.

```bash
docker run --name tde-avaliacoes-validation -e MYSQL_ROOT_PASSWORD=isolated-test-only -e MYSQL_DATABASE=gestao_avaliacoes_test -p 127.0.0.1:33079:3306 -d mysql:8.4
docker exec -e MYSQL_PWD=isolated-test-only tde-avaliacoes-validation mysqladmin ping -uroot
```

Repita o ping até “mysqld is alive”. macOS/Linux:

```bash
export TEST_DATABASE_URI='mysql+pymysql://root:isolated-test-only@127.0.0.1:33079/gestao_avaliacoes_test?charset=utf8mb4'
export ALLOW_TEST_DB_RESET=1
python -m pytest -o addopts="" -q
python scripts/validar_mysql.py
python scripts/validar_colecao.py
python scripts/decodificar_pdf.py docs/evidencias/resposta_pdf.json prova.pdf
unset TEST_DATABASE_URI ALLOW_TEST_DB_RESET
docker rm -f -v tde-avaliacoes-validation
```

Windows PowerShell, após iniciar o mesmo container:

```powershell
$env:TEST_DATABASE_URI='mysql+pymysql://root:isolated-test-only@127.0.0.1:33079/gestao_avaliacoes_test?charset=utf8mb4'
$env:ALLOW_TEST_DB_RESET='1'
python -m pytest -o addopts="" -q
python scripts/validar_mysql.py
python scripts/validar_colecao.py
python scripts/decodificar_pdf.py docs/evidencias/resposta_pdf.json prova.pdf
Remove-Item Env:TEST_DATABASE_URI, Env:ALLOW_TEST_DB_RESET
docker rm -f -v tde-avaliacoes-validation
```

A suíte cria/apaga tabelas via ORM no banco `_test`. O script validar_mysql.py instala o SQL original com nome de banco redirecionado, compara tipos/FKs e usa os hashes/modelos de demonstração. validar_colecao.py pressupõe os dados semeados por esse script e percorre as 80 requisições, substituindo variáveis e verificando os status contra Flask/MySQL. O motor JavaScript e a interface do Postman não foram executados: importar e rodar no Postman é uma verificação manual adicional. O decodificador Python foi executado de fato.

## Limites concretos

- Execução local realizada em macOS/Python 3.14 e MySQL 8.4. Comandos Windows foram fornecidos, mas não executados em Windows.
- Não foram feitos teste de carga, múltiplos hosts, falhas de energia nem garantia de transação distribuída banco/filesystem. Exceções normais de commit e rollback estão cobertas; limite de queda abrupta documentado em templates.md.
- Não há versionamento histórico das questões. Editar texto/alternativas de questão usada afeta provas geradas depois; tipo/disciplina ficam protegidos para não invalidar avaliações.
- A composição de notas precisa ser confirmada com o professor, pois há divergências entre documentos.
- Nenhum banco existente da equipe foi acessado ou alterado. Nenhum envio/publicação foi realizado.
