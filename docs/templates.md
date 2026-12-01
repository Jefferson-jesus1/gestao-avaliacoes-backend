# Templates e PDF

Arquivos UTF-8 em TEMPLATE_DIR, padrão `templates_avaliacao/`. São um subconjunto declarativo de HTML, **não Jinja** nem HTML/CSS completo. Cadastro e edição pelo admin recebem JSON com nome, nome_arquivo e conteudo. Não há execução de Python, comandos, expressões, importações, busca remota ou inclusão de arquivos. Não se interpreta HTML vindo dos campos de negócio: texto é escapado antes do ReportLab.

Tags aceitas: h1, h2, p, b, i, br, hr e pagebreak. Blocos h1/h2/p não podem ser aninhados; aceitam apenas `align="left|center|right"`. b/i são aceitos como agrupamento textual, sem mudança tipográfica nesta versão. br insere quebra de linha; `<hr/>` insere separador; `<pagebreak/>` inicia página. Demais tags/atributos (inclusive URLs e estilos) são rejeitados. Comentários e declarações não são permitidos.

Marcadores: `{{cabecalho}}` opcional; obrigatórios: `{{curso}}`, `{{disciplina}}`, `{{docente}}`, `{{semestre}}`, `{{tipo}}`, `{{data_avaliacao}}`, `{{data_elaboracao}}`, `{{valor}}`, `{{questoes}}`. Questões deve aparecer uma única vez em `<p>{{questoes}}</p>`. Outros marcadores são substituídos por texto, não por código. Layout pode mudar títulos, alinhamento, ordem dos campos, textos fixos, separadores e páginas, permitindo novos templates além dos dois fornecidos.

Validação antecede gravação. FileLock serializa operações entre processos; escrita usa temporário+fsync+replace. Erro de commit restaura o arquivo anterior (ou remove o novo), com rollback do banco. Mudança de nome mantém arquivo antigo até o commit; exclusão do arquivo acontece depois de excluir o registro com sucesso. Não há bloqueio por uso, pois o modelo não relaciona avaliação a template.

Banco e filesystem não compartilham transação distribuída. A compensação cobre exceções normais verificadas pelos testes; desligamento abrupto entre escrita e commit pode deixar arquivo órfão ou conteúdo mais recente. Mantenha backup conjunto e use PATCH com conteudo para reparar inconsistências; arquivo ausente retorna 409, sem PDF incompleto. Todos os workers precisam apontar para o mesmo diretório. Esta limitação operacional não afeta atomicidade das operações apenas SQL.

PDF usa ReportLab/Platypus, fonte TTF Vera fornecida pela biblioteca, parágrafos que quebram entre páginas, margens e numeração. Cabeçalho/ordem/textos são determinados pelo template escolhido. Questões e alternativas são ordenadas, pontuação é exibida, abertas têm linhas de resposta; nenhuma marcação de correta é impressa.

`docs/evidencias/prova_1.pdf` (institucional) e `prova_2.pdf` (compacto) são provas geradas pelos testes com texto longo; PNGs mostram todas as páginas. Conteúdo é exclusivamente demonstrativo. O teste verifica assinatura PDF, texto com acentos, alternativas, pontos, ausência de gabarito e múltiplas páginas. Houve inspeção visual das páginas inicial e final dos modelos.
