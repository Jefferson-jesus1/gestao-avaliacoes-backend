# Checklist de entrega — TDE1

## Banco

- [x] Banco relacional MySQL
- [x] Script SQL único para criação
- [x] Todas as tabelas do projeto modeladas
- [x] PKs e FKs
- [x] Relacionamentos N:N usuário/curso e usuário/disciplina
- [x] E-mail único
- [x] Dados de exemplo
- [x] Índices para consultas frequentes
- [x] Restrições de integridade

## Backend

- [x] Python + Flask
- [x] Programação orientada a objetos
- [x] Separação MVC/camadas
- [x] JWT
- [x] JSON
- [x] Banco configurado por variáveis de ambiente
- [x] Sem senha/URL de banco hardcoded no código
- [x] Login público
- [x] Demais endpoints autenticados

## Usuários

- [x] Criar usuário somente como admin
- [x] Impedir e-mail duplicado
- [x] Atualizar apenas os próprios dados
- [x] Alterar senha própria exigindo senha anterior
- [x] Resetar senha de outro usuário somente como admin
- [x] Remover outro usuário somente como admin
- [x] Bloquear remoção quando há questões
- [x] Bloquear remoção quando há avaliações
- [x] Listar usuários somente como admin
- [x] Paginação executada no banco

## Qualidade da entrega

- [x] README de instalação
- [x] Documentação dos endpoints
- [x] Coleção Postman
- [x] Testes automatizados
- [x] `.env.example`
- [x] `.gitignore` protegendo `.env`
