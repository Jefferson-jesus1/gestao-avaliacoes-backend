# Arquitetura

Python + Flask, Flask-SQLAlchemy/SQLAlchemy, Flask-JWT-Extended, MySQL/PyMySQL. Mantém entidades e relacionamentos do TDE1; SQLite serve apenas para testes rápidos.

| Camada | Responsabilidade | Exemplo |
|---|---|---|
| routes | URLs e métodos HTTP | domain_routes.py |
| controllers | Adaptar JSON/query params e respostas HTTP | DomainController |
| services | Regras, perfis, validação do estado final e transações | CatalogService, QuestionService, EvaluationService, TemplateService, PdfService |
| repositories | Consultas SQL, paginação e persistência | UsuarioRepository, DomainRepository |
| models | Entidades e relacionamentos | Usuario, Curso, Disciplina, Questao, OpcaoQuestao, Avaliacao, AvaliacaoQuestao, TemplateAvaliacao |

O professor chama regras de negócio de controller e classes com endpoints de serviços. Aqui essas responsabilidades ficam respectivamente em services e routes/controllers. A separação MVC solicitada é preservada sem camada de visão. Os serviços montam condições de autorização e filtros, usando SQLAlchemy e o repositório para executar consultas/paginação; não há uma classe duplicada por operação.

JWT contém identidade; before_request valida assinatura/expiração, busca usuário atual e disponibiliza g.usuario. Claims de perfil não autorizam ações: o perfil atual do banco é usado. Login é público; todas as rotas registradas de negócio são autenticadas. Não existe static/frontend público.

Usuário↔curso e usuário↔disciplina são relações N:N independentes. Curso→disciplina, disciplina→questão, usuário→questão/avaliação são 1:N. Avaliação↔questão usa entidade de associação com ordem e valor; UNIQUE por questão e ordem dentro da prova. As opções pertencem à questão. O template é escolhido na geração; não tem FK em avaliação.

Listagens constroem SELECT ordenado, aplicam WHERE de visibilidade/filtros e db.paginate (LIMIT/OFFSET/COUNT). Não há slicing Python para paginar. Ordenações locais em alternativas e na composição completa do PDF organizam conteúdo limitado/da prova, não substituem paginação de endpoints.

Criação/substituição de questões, alternativas e avaliações valida o conjunto final antes de escrever. Remoções de filhos fazem flush antes das inserções para não colidir UNIQUE durante reordenação. O commit é único; IntegrityError gera rollback/409. Locks FOR UPDATE protegem registros lidos em mutações no MySQL. Exclusão da avaliação remove seus vínculos; preserva questões. Exclusões de curso/disciplina/usuário verificam dependências e contam com FKs como proteção adicional.

ORM usa variantes INTEGER UNSIGNED no MySQL e Integer no SQLite, com FKs ON UPDATE CASCADE e ON DELETE compatíveis com o SQL. CHECKs de questão, avaliação e associação foram alinhados ao schema; enum é validado nos serviços e definido no banco. Datas têm representação ISO; pontuação usa Decimal e Numeric(5,2).

Arquivos de template usam validação restrita e compensação de filesystem coordenada com commit (detalhes e limite de queda abrupta em templates.md). PDF é documento real, retornado em JSON/base64. Configuração e segredos vêm do ambiente. Não se reaplica schema automaticamente.
