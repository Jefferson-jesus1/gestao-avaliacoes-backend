# Checklist AV2

Origem: lista final de backend-AV2.pdf. Regras das seções anteriores contextualizam a implementação. Evidências em tests/test_tde2_av2.py e docs/evidencias.

- [x] 01 Criar avaliação completa com questões numa transação; autor vinculado.
- [x] 02 Atualizar avaliação preservando consistência, inclusive alteração conjunta de questões/contagens/valor.
- [x] 03 Remover avaliação por autor/admin, preservando questões.
- [x] 04 Associar questões: conjunto completo, disciplina, contagens, ordens/IDs únicos e pontuação; rollback e reordenação.
- [x] 05 Listagem geral por admin, paginada em SQL.
- [x] 06 Listagem por disciplina, via filtro SQL.
- [x] 07 Listagem por autor, sem exposição de terceiros ao perfil autor.
- [x] 08 Listagem por disciplina/autor, filtros combinados antes da paginação e do total.
- [x] 09 PDF real com template escolhido, permitido somente ao autor; base64 em JSON, script de decodificação, acentos, texto longo e múltiplas páginas.
- [x] 10 Incluir template por admin com arquivo e conteúdo reais, extensível além dos exemplos.
- [x] 11 Alterar template por admin; validação de formato seguro, compensação de arquivo em falha de banco.
- [x] 12 Remover template por admin, sem bloqueio fictício por uso.

- [x] Teste dos 12 tipos TIPOS_AVALIACAO.
- [x] Dois modelos diferentes gerados, renderizados e inspecionados visualmente.
- [x] Sem gabarito impresso; questões de outro autor da mesma disciplina permitidas.
- [x] Provas e imagens de demonstração incluídas em docs/evidencias.

Limite operacional: banco e arquivos não têm transação distribuída; ver docs/templates.md para queda abrupta entre passos. Não é afirmada tolerância a crash nesse intervalo.
