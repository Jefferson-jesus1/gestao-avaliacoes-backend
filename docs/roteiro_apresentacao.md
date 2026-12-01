# Roteiro de apresentação — 01/12/2026

Entrega em 29/11/2026 às 23h59. A participação individual conta; divisão abaixo é uma sugestão para cinco integrantes. Todos devem executar o fluxo e explicar os limites. A composição das notas deve ser confirmada com o professor.

## Demonstração (12–15 minutos)

1. Mostrar diagrama de entidades e camadas. Explicar nomes diferentes da nomenclatura do professor: services contém regras; routes/controllers expõe HTTP. Não há interface.
2. Iniciar API com MySQL e importar Postman. Login admin; listar usuários com per_page=1. Tentar operação sem JWT (401) e criação de curso por autor (403).
3. Admin cria curso/disciplina; associa dois autores à disciplina, independentemente de vínculo de curso. Listar vínculos paginados. Repetir associação: resultado idempotente. Tentar remover curso vinculado (409).
4. Autor cria questão aberta e múltipla escolha. Mostrar validação de correta única. Segundo autor não edita questão alheia. Admin não cria questão. Admin sem vínculo não lista questões.
5. Autor cria avaliação com lista completa de questões (inclusive questão de outro autor). Conferir contagens, soma Decimal, curso/disciplina. Enviar total incorreto: 400, nenhuma criação parcial.
6. Reordenar questões via PUT da lista completa. Explicar flush de remoções para evitar UNIQUE. Editar valor e lista juntos. Mostrar filtros de avaliações e total 0 para segundo autor filtrando o primeiro.
7. Admin cadastra e edita template via JSON. Autor gera duas provas com templates diferentes. Salvar JSON e executar scripts/decodificar_pdf.py; abrir PDFs. Mostrar acentos, questões ordenadas, valores, respostas abertas e ausência de gabarito. Admin recebe 403 para gerar PDF alheio.
8. Tentar excluir questão usada (409); excluir avaliação; questões permanecem. Mostrar testes SQLite/MySQL e evidências renderizadas.

## Estudo individual sugerido

| Integrante / parte | Perguntas que precisa conseguir responder e demonstrar |
|---|---|
| 1 — autenticação e usuários | Como o JWT é validado? Por que consultar perfil no banco? O que ocorre com token de usuário excluído? Como se armazena senha? Qual a diferença entre reset e troca própria? Como impedir autopromoção? |
| 2 — catálogo e vínculos | O que é N:N? Por que vínculos de curso e disciplina são independentes? Quem administra? Como garantir lote atômico e idempotência? Qual dependente bloqueia exclusão? Por que UNSIGNED importa nas FKs? |
| 3 — questões | Como validar o estado final de PATCH? Como trocar tipo sem deixar alternativas inválidas? Por que só uma correta? Quem pode editar questão alheia? Por que tipo/disciplina de questão usada são protegidos, mas texto pode mudar? |
| 4 — avaliações e persistência | Como aplicar permissão antes de COUNT/LIMIT? Qual a diferença entre Decimal e float? O que são commit/rollback/flush? Como substituir e reordenar sem colisão? Por que não usar inserções unitárias de questões? |
| 5 — templates e PDF | Como cadastrar novo layout? Por que não executar Jinja recebido do cliente? Como impedir traversal/URLs? Como escapar texto? Por que base64? Como o PDF quebra páginas? Qual o limite de consistência entre arquivo e banco numa queda abrupta? |

Todos: repetir os testes, localizar uma regra no service e seu teste, explicar códigos HTTP 400/401/403/404/409/415 e identificar o SQL destrutivo. Revisar docs/matriz_requisitos.md para distinguir o que veio do enunciado das decisões técnicas.
