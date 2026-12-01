# Banco existente

Não há alteração de esquema necessária para esta continuação. Os modelos foram alinhados ao SQL original: inteiros UNSIGNED no dialeto MySQL (inclusive PK/FK, carga, contagens e ordens), ON UPDATE CASCADE e CHECKs já presentes no SQL.

Não execute `schema.sql` em banco existente: ele apaga dados. Faça backup, instale dependências, copie os templates e configure TEMPLATE_DIR. Confira com `SHOW CREATE TABLE nome_da_tabela` e compare ao schema antes de subir. Em instalações antigas criadas via ORM com inteiros SIGNED, não altere uma FK isoladamente: planeje conversão conjunta após backup; o projeto original distribuído cria UNSIGNED pelo SQL.

Não há migração destrutiva automática nem execução de SQL na inicialização. MySQL anterior a 8.0.16 pode ignorar CHECK; serviços repetem as validações de negócio. A integração desta entrega usa MySQL 8.4.
