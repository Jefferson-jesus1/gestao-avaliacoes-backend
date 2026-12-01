# Endpoints

Prefixo `/api/v1`; somente `POST /auth/login` é público. Use JSON e Bearer JWT. PUT/PATCH de entidades aceitam atualização parcial e validam o estado final; campos desconhecidos são rejeitados. IDs são inteiros positivos, booleanos não valem como números. Todas as listagens recebem `page`/`per_page`, máximo 100.

| Método | Caminho | Permissão / função |
|---|---|---|
| POST | /auth/login | Público: email, senha; retorna token |
| POST | /usuarios | Admin: email, nome, tipo, senha |
| GET | /usuarios | Admin; filtro busca |
| GET | /usuarios/me | Próprios dados |
| GET, PUT | /usuarios/{id} | Próprio usuário; atualização de nome/email |
| PATCH | /usuarios/me/senha | senha_atual e nova_senha |
| PATCH | /usuarios/{id}/reset-senha | Admin, outro usuário; DEFAULT_RESET_PASSWORD |
| DELETE | /usuarios/{id} | Admin, outro usuário sem questões/avaliações |
| GET | /usuarios/{id}/cursos ou /disciplinas | Admin ou próprio usuário; paginado |
| PUT, DELETE | /usuarios/{id}/cursos/{curso_id} | Admin; idempotente |
| PUT, DELETE | /usuarios/{id}/disciplinas/{disciplina_id} | Admin; idempotente |
| PUT, DELETE | /usuarios/{id}/cursos ou /disciplinas | Admin; lote {"ids":[1,2]} atômico, 1 a 100 IDs, sem repetição |
| GET, POST | /cursos | Autenticado lista; admin cria |
| GET, PUT, PATCH, DELETE | /cursos/{id} | Autenticado consulta; admin altera/remove |
| GET, POST | /disciplinas | Autenticado lista (curso_id opcional); admin cria |
| GET, PUT, PATCH, DELETE | /disciplinas/{id} | Autenticado consulta; admin altera/remove |
| GET | /cursos/{id}/disciplinas | Autenticado, paginado |
| POST | /questoes | Perfil autor vinculado à disciplina |
| GET | /questoes?disciplina_id={id} | Vínculo com disciplina obrigatório até para admin |
| GET | /disciplinas/{id}/questoes | Mesma listagem paginada |
| PUT, PATCH, DELETE | /questoes/{id} | Próprio autor ou admin; usada não pode ser excluída |
| POST | /avaliacoes | Perfil autor vinculado; questões completas obrigatórias |
| GET | /avaliacoes | Admin: todas; autor: só suas; filtros disciplina_id, autor_id |
| GET, PUT, PATCH, DELETE | /avaliacoes/{id} | Admin ou próprio autor |
| GET | /avaliacoes/{id}/questoes | Visibilidade da avaliação, paginado |
| PUT | /avaliacoes/{id}/questoes | Substitui conjunto completo: {"questoes":[...]} |
| POST | /avaliacoes/{id}/pdf | Somente próprio autor: {"template_id":1} |
| GET, POST | /templates | Autenticado lista; admin cadastra |
| GET, PUT, PATCH, DELETE | /templates/{id} | Autenticado consulta; admin altera/remove |

## Campos e limites

- Curso: nome (150), descricao (12000), formato_aula: presencial, EAD, semi-presencial.
- Disciplina: nome (150), descricao (12000), carga_horaria (inteiro 1 a 10000), turno: Vespertino/Noturno, curso_id existente. Nome único no curso.
- Questão: tipo aberta/multipla_escolha; nivel_dificuldade facil/media/dificil; descricao (12000); disciplina_id; quantidade_opcoes nula/ausente para aberta ou inteiro 2 a 20 para múltipla escolha; opcoes com texto (4000), correta booleano e ordem inteira 1 a 10000. Exatamente uma correta; ordens distintas. autor_id é derivado do JWT e rejeitado no corpo.
- Avaliação: curso_id, disciplina_id, semestre (20), docente (150), data_avaliacao e data_elaboracao em YYYY-MM-DD, tipo dos 12 TIPOS_AVALIACAO, valor positivo até 999.99 (até duas casas), qtd_abertas e qtd_multipla_escolha (0 a 200). data_elaboracao omitida usa data do servidor em America/Bahia. Questões: lista de 1 a 200 itens com questao_id, valor_questao positivo até 999.99 e ordem (1 a 10000). IDs/ordens únicos, disciplina coerente, contagens exatas e soma Decimal igual ao valor. Valor é devolvido como string decimal. Prefira enviar string decimal para evitar arredondamento no cliente.
- Template: nome (150), nome_arquivo (255, nome simples .html), conteudo (30000). Criação exige conteúdo. Edição permite reparar arquivo ausente enviando conteudo e preservar/alterar nome_arquivo. GET por ID inclui conteúdo; listagem traz metadados. Veja templates.md.
- Corpo HTTP máximo: 1 MiB (413 JSON acima do limite). Descrições/carga/quantidades e limites de lotes são decisões técnicas.

## Exemplo completo de avaliação

```json
{
  "curso_id": 1,
  "disciplina_id": 1,
  "semestre": "2026.2",
  "docente": "Professor Exemplo",
  "data_avaliacao": "2026-11-29",
  "tipo": "AV2",
  "valor": "10.00",
  "qtd_multipla_escolha": 1,
  "qtd_abertas": 1,
  "questoes": [
    {"questao_id": 1, "valor_questao": "4.00", "ordem": 1},
    {"questao_id": 2, "valor_questao": "6.00", "ordem": 2}
  ]
}
```

Para alterar contagens, valor e questões juntos, envie todos os campos alterados em um PUT/PATCH da avaliação. Uma alteração que deixe o conjunto inconsistente retorna 400 e faz rollback. PUT de questões sozinho preserva os demais campos. Reordenação remove os vínculos antigos e faz flush antes de inserir os novos dentro da mesma transação.

Listagem de avaliações por disciplina/autor usa o mesmo endpoint com filtros combináveis. Um autor filtrando outro autor recebe lista vazia e total 0. Consulta por ID/associações/edição de avaliação de terceiro retorna 404.

O formato de paginação permanece: dados; paginacao com pagina, por_pagina, total_itens, total_paginas, tem_proxima, tem_anterior. Usuários mantém compatibilidade do TDE1: parâmetros inteiros menores que 1 são ajustados para 1. Nas novas listagens, menores que 1 retornam 400.
