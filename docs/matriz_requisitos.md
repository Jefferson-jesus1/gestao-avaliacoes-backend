# Matriz de requisitos

Escopo literal: TDE2 = 18 itens de TDE-Backend-2.pdf; AV2 = 12 itens da lista final de backend-AV2.pdf. TDE-Backend-1.pdf fornece contexto e TDE1 preservado. Os três PDFs estão em `enuciados/`. Testes listados estão em tests/test_tde2_av2.py, exceto regressões com nomes em português nos arquivos originais. “Implementado/testado” se refere ao comportamento automatizado; detalhes da execução e limitações em validacao.md.

| ID | Requisito literal | Documento | Implementação | Teste de comportamento | Situação |
|---|---|---|---|---|---|
| T2-01 | Reset de senha | TDE-Backend-2.pdf, lista TDE2 e regras | UsuarioService.resetar_senha | test_admin_reseta_senha; test_admin_matrix | Implementado/testado |
| T2-02 | Redefinição própria | TDE-Backend-2.pdf, lista TDE2 e regras | UsuarioService.alterar_senha_propria | test_alteracao_senha_com_sucesso; test_alteracao_senha_exige_senha_anterior | Implementado/testado |
| T2-03 | Associar usuário a disciplinas | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.links | test_links_batch_atomic_idempotent_paginated | Implementado/testado |
| T2-04 | Associar usuário a cursos | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.links | test_links_batch_atomic_idempotent_paginated | Implementado/testado |
| T2-05 | Listar usuários | TDE-Backend-2.pdf, lista TDE2 e regras | UsuarioRepository.listar_paginado | test_listagem_e_paginacao_admin; test_autor_nao_lista_usuarios | Implementado/testado |
| T2-06 | Criar cursos | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.write | test_catalog_crud_conflicts_and_absent; test_bad_catalog | Implementado/testado |
| T2-07 | Editar cursos | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.write | test_catalog_crud_conflicts_and_absent; test_admin_matrix | Implementado/testado |
| T2-08 | Listar cursos | TDE-Backend-2.pdf, lista TDE2 e regras | DomainController.catalog / Repo.paginate | test_pagination_executes_limit_in_sql | Implementado/testado |
| T2-09 | Remover cursos | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.delete | test_catalog_crud_conflicts_and_absent; test_only_user_links_block_deletion | Implementado/testado |
| T2-10 | Criar disciplinas | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.write | test_catalog_crud_conflicts_and_absent; test_bad_catalog | Implementado/testado |
| T2-11 | Editar disciplinas | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.write | test_catalog_crud_conflicts_and_absent; test_discipline_course_coherence | Implementado/testado |
| T2-12 | Remover disciplinas | TDE-Backend-2.pdf, lista TDE2 e regras | CatalogService.delete | test_catalog_crud_conflicts_and_absent; test_only_user_links_block_deletion | Implementado/testado |
| T2-13 | Listar disciplinas | TDE-Backend-2.pdf, lista TDE2 e regras | DomainController.catalog | test_pagination_executes_limit_in_sql | Implementado/testado |
| T2-14 | Listar disciplinas por curso | TDE-Backend-2.pdf, lista TDE2 e regras | DomainController.course_disciplines | test_catalog_crud_conflicts_and_absent | Implementado/testado |
| T2-15 | Criar questões | TDE-Backend-2.pdf, lista TDE2 e regras | QuestionService.write | test_question_permissions_and_state; test_invalid_question | Implementado/testado |
| T2-16 | Editar questões | TDE-Backend-2.pdf, lista TDE2 e regras | QuestionService.write | test_question_permissions_and_state; test_question_replacement_integrity_failure_restores_options | Implementado/testado |
| T2-17 | Remover questões | TDE-Backend-2.pdf, lista TDE2 e regras | QuestionService.delete | test_evaluation_visibility_and_used_question; test_question_permissions_and_state | Implementado/testado |
| T2-18 | Listar questões por disciplina | TDE-Backend-2.pdf, lista TDE2 e regras | QuestionService.listing | test_question_permissions_and_state; test_pagination_executes_limit_in_sql | Implementado/testado |
| AV-01 | Criar avaliações | backend-AV2.pdf, lista final e regras | EvaluationService.write | test_all_evaluation_types; test_invalid_evaluation_atomic; test_creation_evaluation_permissions | Implementado/testado |
| AV-02 | Atualizar avaliações | backend-AV2.pdf, lista final e regras | EvaluationService.write | test_reordering_and_atomic_joint_edit; test_eval_admin_edit_and_complete_rollback_after_insert_failure | Implementado/testado |
| AV-03 | Remover avaliações | backend-AV2.pdf, lista final e regras | EvaluationService.delete | test_evaluation_visibility_and_used_question | Implementado/testado |
| AV-04 | Associar questões à avaliação | backend-AV2.pdf, lista final e regras | EvaluationService.associations / replace | test_association_validation; test_reordering_and_atomic_joint_edit | Implementado/testado |
| AV-05 | Listagem geral | backend-AV2.pdf, lista final e regras | EvaluationService.listing | test_evaluation_visibility_and_used_question; test_pagination_executes_limit_in_sql | Implementado/testado |
| AV-06 | Listagem por disciplina | backend-AV2.pdf, lista final e regras | EvaluationService.listing | test_evaluation_visibility_and_used_question | Implementado/testado |
| AV-07 | Listagem por autor | backend-AV2.pdf, lista final e regras | EvaluationService.listing | test_evaluation_visibility_and_used_question | Implementado/testado |
| AV-08 | Listagem por disciplina/autor | backend-AV2.pdf, lista final e regras | EvaluationService.listing | test_evaluation_visibility_and_used_question | Implementado/testado |
| AV-09 | PDF com template escolhido | backend-AV2.pdf, lista final e regras | PdfService.generate | test_pdf_real_selected_template_permissions_accents_multipage | Implementado/testado |
| AV-10 | Incluir templates | backend-AV2.pdf, lista final e regras | TemplateService.write | test_template_lifecycle_and_rollback; test_template_create_and_delete_commit_failure | Implementado/testado |
| AV-11 | Alterar templates | backend-AV2.pdf, lista final e regras | TemplateService.write | test_template_lifecycle_and_rollback | Implementado/testado |
| AV-12 | Remover templates | backend-AV2.pdf, lista final e regras | TemplateService.delete | test_template_lifecycle_and_rollback; test_template_create_and_delete_commit_failure | Implementado/testado |

## Requisitos transversais (enunciados e solicitação de continuação)

| Requisito / origem | Implementação | Teste / evidência | Situação |
|---|---|---|---|
| Flask/POO/camadas, banco relacional, variáveis de ambiente — três PDFs | app/, Config, repositories/services/controllers/routes | suíte HTTP; scripts/validar_mysql.py | Implementado/testado |
| Somente login público, JWT — três PDFs | before_request, handlers JWT | test_all_business_requires_jwt; testes originais de login | Implementado/testado |
| Perfil atual e usuário removido — solicitação | consulta no banco por requisição | test_removed_user_and_live_role | Implementado/testado |
| JSON e paginação em disco — três PDFs | body, handlers, Repo.paginate, UsuarioRepository | test_json_transport; test_pagination_executes_limit_in_sql | Implementado/testado |
| Exclusão de usuário com conteúdo e sem autopromoção — gestão de usuários | UsuarioService | test_evaluation_visibility_and_used_question; test_usuario_nao_pode_alterar_tipo | Implementado/testado |
| Validação de tipos/enums/datas/Decimal — solicitação/modelagem | api.py e services | test_bad_catalog, test_invalid_question, test_invalid_evaluation_atomic, test_null_boolean_evaluation | Implementado/testado |
| Atomicidade e integridade — solicitação | validação antes das gravações, commit/rollback e FKs | testes de falha injetada em criação, substituição e templates | Implementado/testado |
| SQL/ORM UNSIGNED e FKs — solicitação | variantes MySQL, CHECKs e onupdate/ondelete | scripts/validar_mysql.py | Conferência em MySQL isolado |
| Template seguro e arquivo real — solicitação | TemplateParser, path, FileLock, escrita atômica e compensação | traversal, injection e rollback; templates.md | Implementado/testado; limite de crash documentado |
| PDF em JSON, acentos, sem gabarito — solicitação e PDF do professor | ReportLab + base64 + decodificar_pdf.py | teste PDF; provas e PNGs em evidencias/ | Gerado/renderizado/inspecionado |
| Documentação, coleção, roteiro e ZIP — solicitação | README, docs/, postman/, empacotar.py | validacao.md e integridade do ZIP | Entregue |

## Decisões técnicas que preenchem lacunas

| Decisão (não é exigência literal adicional do professor) | Justificativa / efeito | Implementação e teste |
|---|---|---|
| Admin administra vínculos; próprio usuário consulta | Enunciado não define gestor. Nenhuma obrigação prévia de vínculo ao curso | CatalogService.links; test_links_batch_atomic_idempotent_paginated |
| Associação unitária repetida é idempotente, lote duplicado é 400 | Evita duplicação e ambiguidade sem criação parcial | mesmo serviço/teste |
| Múltipla escolha tem mínimo duas alternativas e uma única correta | Consistência apoiada no campo quantidade, no CHECK e no atributo correta | QuestionService; test_invalid_question |
| Questão usada pode mudar texto, nível e alternativas; tipo/disciplina não | Preserva contagens e disciplina das avaliações sem bloquear toda edição. Provas futuras refletem o conteúdo atualizado, sem versionamento histórico | test_evaluation_visibility_and_used_question |
| Disciplina com avaliação não troca curso | Evita incoerência com curso gravado na avaliação | test_discipline_course_coherence |
| Criação de avaliação restrita a perfil autor vinculado | Texto associa elaboração ao autor e não concede criação ao admin | test_creation_evaluation_permissions |
| data_elaboracao omitida recebe data atual America/Bahia | Conveniência sem aceitar datas inválidas ou nulas explícitas | test_all_evaluation_types; test_null_boolean_evaluation |
| Soma das questões igual ao total e pontuação positiva | Consistência de pontuação, não igualdade literal no enunciado | test_association_validation |
| Avaliação deve ser criada completa e ter ao menos uma questão | CHECK existente e contagens finais exatas; lista inteira permite chegar ao estado válido atomicamente | test_invalid_evaluation_atomic; test_reordering_and_atomic_joint_edit |
| Um GET de avaliações atende quatro listagens com filtros | Reduz duplicação, sempre WHERE antes da contagem | test_evaluation_visibility_and_used_question |
| Consulta alheia por autor retorna 404; filtro alheio vazio | Preserva privacidade inclusive existência e total | mesmo teste |
| PDF base64 em JSON com nome e MIME | Concilia transporte JSON com documento binário real | teste PDF; decodificar_pdf.py |
| Subconjunto HTML restrito em vez de Jinja irrestrito | Layout editável sem execução, leitura de arquivos ou rede | TemplateParser; test_template_injection |
| Limites de 1 MiB/corpo, 12000/descrição, 20 opções, 200 questões e 100 vínculos/lote | Recursos previsíveis; limites de strings de colunas mantidos | api.py e testes de tipos/limites |
| Somente MySQL é banco oficial; SQLite com FK é teste rápido | Mantém stack inicial, valida comportamento também no MySQL isolado | conftest.py, validacao.md |
