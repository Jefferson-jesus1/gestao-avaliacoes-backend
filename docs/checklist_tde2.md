# Checklist TDE2

Origem: lista explícita de TDE-Backend-2.pdf, com regras das seções de gestão. Evidências em testes/test_auth.py, tests/test_usuarios.py e tests/test_tde2_av2.py; resultados em docs/evidencias.

- [x] 01 Reset de senha por admin para DEFAULT_RESET_PASSWORD; regressão do TDE1.
- [x] 02 Redefinição própria com senha anterior; regressão do TDE1.
- [x] 03 Associação a múltiplas disciplinas: adicionar/remover/listar e lote atômico.
- [x] 04 Associação a múltiplos cursos: adicionar/remover/listar e lote atômico.
- [x] 05 Listagem de usuários exclusiva de admin, paginada em SQL.
- [x] 06 Criação de cursos por admin, enums e campos validados.
- [x] 07 Edição de cursos por admin.
- [x] 08 Listagem de cursos por autenticados, paginada.
- [x] 09 Remoção de cursos bloqueada com dependentes/vínculos.
- [x] 10 Criação de disciplinas por admin, FK e nome único por curso.
- [x] 11 Edição de disciplinas, proteção de curso quando há avaliação.
- [x] 12 Remoção de disciplinas bloqueada com dependentes/vínculos.
- [x] 13 Listagem geral de disciplinas paginada.
- [x] 14 Listagem por curso via filtro e rota aninhada, paginada.
- [x] 15 Criação de questões por autor vinculado, autoria derivada do JWT.
- [x] 16 Edição de questões por autor/admin; alternativas e estado final validados atomicamente.
- [x] 17 Remoção de questões por autor/admin, bloqueada quando usadas.
- [x] 18 Listagem de questões por disciplina exige vínculo até de admin, paginada.

Decisões: admin gerencia vínculos; próprio usuário consulta; curso não é pré-requisito de vínculo à disciplina. Associação unitária repetida é idempotente; repetição dentro de lote é erro 400. Múltipla escolha exige 2 a 20 opções e uma correta; limites e política estão na matriz.
