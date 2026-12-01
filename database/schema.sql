-- ATENÇÃO: INSTALAÇÃO LIMPA DESTRUTIVA. APAGA TODAS AS TABELAS E DADOS.
-- Não reaplicar em banco com dados a preservar. Faça backup.
-- ============================================================
-- TDE - Sistema de Gestão de Avaliações
-- SGBD: MySQL 5.7+ / 8+ (compatível com MariaDB 10.2+)
-- Este script cria TODA a estrutura prevista no projeto e
-- insere dados de exemplo. A API do TDE1 implementa inicialmente
-- autenticação, usuários, TDE2 e AV2.
-- ============================================================

CREATE DATABASE IF NOT EXISTS gestao_avaliacoes
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE gestao_avaliacoes;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS avaliacao_questoes;
DROP TABLE IF EXISTS opcoes_questao;
DROP TABLE IF EXISTS avaliacoes;
DROP TABLE IF EXISTS questoes;
DROP TABLE IF EXISTS usuario_disciplina;
DROP TABLE IF EXISTS usuario_curso;
DROP TABLE IF EXISTS templates_avaliacao;
DROP TABLE IF EXISTS disciplinas;
DROP TABLE IF EXISTS cursos;
DROP TABLE IF EXISTS usuarios;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE usuarios (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    email VARCHAR(255) NOT NULL,
    nome VARCHAR(150) NOT NULL,
    tipo ENUM('admin', 'autor') NOT NULL,
    senha_hash VARCHAR(255) NOT NULL,
    criado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_usuarios_email UNIQUE (email)
) ENGINE=InnoDB;

CREATE TABLE cursos (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nome VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    formato_aula ENUM('presencial', 'EAD', 'semi-presencial') NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_cursos_nome UNIQUE (nome)
) ENGINE=InnoDB;

CREATE TABLE disciplinas (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nome VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    carga_horaria INT UNSIGNED NOT NULL,
    turno ENUM('Vespertino', 'Noturno') NOT NULL,
    curso_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_disciplina_curso_nome UNIQUE (curso_id, nome),
    CONSTRAINT fk_disciplina_curso
        FOREIGN KEY (curso_id) REFERENCES cursos(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE usuario_curso (
    usuario_id INT UNSIGNED NOT NULL,
    curso_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (usuario_id, curso_id),
    CONSTRAINT fk_usuario_curso_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_usuario_curso_curso
        FOREIGN KEY (curso_id) REFERENCES cursos(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE usuario_disciplina (
    usuario_id INT UNSIGNED NOT NULL,
    disciplina_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (usuario_id, disciplina_id),
    CONSTRAINT fk_usuario_disciplina_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_usuario_disciplina_disciplina
        FOREIGN KEY (disciplina_id) REFERENCES disciplinas(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE questoes (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    tipo ENUM('aberta', 'multipla_escolha') NOT NULL,
    nivel_dificuldade ENUM('facil', 'media', 'dificil') NOT NULL,
    descricao TEXT NOT NULL,
    disciplina_id INT UNSIGNED NOT NULL,
    autor_id INT UNSIGNED NOT NULL,
    quantidade_opcoes INT UNSIGNED NULL,
    PRIMARY KEY (id),
    CONSTRAINT ck_questao_quantidade_opcoes CHECK (
        (tipo = 'aberta' AND quantidade_opcoes IS NULL)
        OR
        (tipo = 'multipla_escolha' AND quantidade_opcoes IS NOT NULL AND quantidade_opcoes >= 2)
    ),
    CONSTRAINT fk_questao_disciplina
        FOREIGN KEY (disciplina_id) REFERENCES disciplinas(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_questao_autor
        FOREIGN KEY (autor_id) REFERENCES usuarios(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE opcoes_questao (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    questao_id INT UNSIGNED NOT NULL,
    texto TEXT NOT NULL,
    correta BOOLEAN NOT NULL DEFAULT FALSE,
    ordem INT UNSIGNED NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_opcao_questao_ordem UNIQUE (questao_id, ordem),
    CONSTRAINT fk_opcao_questao
        FOREIGN KEY (questao_id) REFERENCES questoes(id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE avaliacoes (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    curso_id INT UNSIGNED NOT NULL,
    disciplina_id INT UNSIGNED NOT NULL,
    autor_id INT UNSIGNED NOT NULL,
    semestre VARCHAR(20) NOT NULL,
    docente VARCHAR(150) NOT NULL,
    data_avaliacao DATE NOT NULL,
    data_elaboracao DATE NOT NULL,
    tipo ENUM(
        'AV1',
        'AV1-SEGUNDA-CHAMADA',
        'AV1-ADAPTADA',
        'AV1-ADAPTADA-SEGUNDA-CHAMADA',
        'AV2',
        'AV2-SEGUNDA-CHAMADA',
        'AV2-ADAPTADA',
        'AV2-ADAPTADA-SEGUNDA-CHAMADA',
        'FINAL',
        'FINAL-SEGUNDA-CHAMADA',
        'FINAL-ADAPTADA',
        'FINAL-ADAPTADA-SEGUNDA-CHAMADA'
    ) NOT NULL,
    valor DECIMAL(5,2) NOT NULL,
    qtd_multipla_escolha INT UNSIGNED NOT NULL DEFAULT 0,
    qtd_abertas INT UNSIGNED NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT ck_avaliacao_valor CHECK (valor > 0),
    CONSTRAINT ck_avaliacao_qtd_questoes CHECK ((qtd_multipla_escolha + qtd_abertas) > 0),
    CONSTRAINT fk_avaliacao_curso
        FOREIGN KEY (curso_id) REFERENCES cursos(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_avaliacao_disciplina
        FOREIGN KEY (disciplina_id) REFERENCES disciplinas(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_avaliacao_autor
        FOREIGN KEY (autor_id) REFERENCES usuarios(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE avaliacao_questoes (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    avaliacao_id INT UNSIGNED NOT NULL,
    questao_id INT UNSIGNED NOT NULL,
    valor_questao DECIMAL(5,2) NOT NULL,
    ordem INT UNSIGNED NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_avaliacao_questao UNIQUE (avaliacao_id, questao_id),
    CONSTRAINT uq_avaliacao_ordem UNIQUE (avaliacao_id, ordem),
    CONSTRAINT ck_avaliacao_questao_valor CHECK (valor_questao > 0),
    CONSTRAINT fk_avaliacao_questao_avaliacao
        FOREIGN KEY (avaliacao_id) REFERENCES avaliacoes(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_avaliacao_questao_questao
        FOREIGN KEY (questao_id) REFERENCES questoes(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE templates_avaliacao (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nome VARCHAR(150) NOT NULL,
    nome_arquivo VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_template_nome UNIQUE (nome),
    CONSTRAINT uq_template_arquivo UNIQUE (nome_arquivo)
) ENGINE=InnoDB;

-- Índices para filtros/listagens frequentes e paginação em banco.
CREATE INDEX idx_usuarios_nome ON usuarios(nome);
CREATE INDEX idx_disciplinas_curso ON disciplinas(curso_id);
CREATE INDEX idx_questoes_disciplina ON questoes(disciplina_id);
CREATE INDEX idx_questoes_autor ON questoes(autor_id);
CREATE INDEX idx_avaliacoes_disciplina ON avaliacoes(disciplina_id);
CREATE INDEX idx_avaliacoes_curso ON avaliacoes(curso_id);
CREATE INDEX idx_avaliacoes_autor ON avaliacoes(autor_id);

-- ============================================================
-- DADOS DE EXEMPLO
-- Senhas para demonstração:
-- admin@tde.local  -> Admin@123
-- autor@tde.local  -> Autor@123
-- autor2@tde.local -> Autor2@123
-- Os valores armazenados abaixo são hashes PBKDF2-SHA256.
-- ============================================================

INSERT INTO usuarios (id, email, nome, tipo, senha_hash) VALUES
(1, 'admin@tde.local', 'Administrador TDE', 'admin', 'pbkdf2_sha256$260000$6yOXgpTr7/CuC6DHd7XyGg==$BZo2tLs16GmjQppiEEVLbOlk16alUA6RonqyLVPXSSk='),
(2, 'autor@tde.local', 'Autor Exemplo', 'autor', 'pbkdf2_sha256$260000$kMl0g3TqQXh7rNcbk2va3A==$f7vGxS0+s2ldRcB01iUpshmBac0gEiCsIlYrAiM9LIc='),
(3, 'autor2@tde.local', 'Autor Sem Conteúdo', 'autor', 'pbkdf2_sha256$260000$fllnrgRboZMu3lbtC8CHBA==$B3UZvDqeh9orU/BQo4tPSTTZHWZT55gyAiZn6OAvBJA=');

INSERT INTO cursos (id, nome, descricao, formato_aula) VALUES
(1, 'Análise e Desenvolvimento de Sistemas', 'Curso superior de tecnologia em desenvolvimento de sistemas.', 'presencial');

INSERT INTO disciplinas (id, nome, descricao, carga_horaria, turno, curso_id) VALUES
(1, 'Programação Orientada a Serviços', 'Disciplina voltada ao desenvolvimento de APIs e serviços backend.', 60, 'Noturno', 1);

INSERT INTO usuario_curso (usuario_id, curso_id) VALUES
(2, 1),
(3, 1);

INSERT INTO usuario_disciplina (usuario_id, disciplina_id) VALUES
(2, 1),
(3, 1);

INSERT INTO questoes (id, tipo, nivel_dificuldade, descricao, disciplina_id, autor_id, quantidade_opcoes) VALUES
(1, 'multipla_escolha', 'facil', 'Qual método HTTP é normalmente utilizado para criação de um novo recurso em uma API REST?', 1, 2, 4),
(2, 'aberta', 'media', 'Explique a finalidade de um token JWT em uma API.', 1, 2, NULL);

INSERT INTO opcoes_questao (questao_id, texto, correta, ordem) VALUES
(1, 'GET', FALSE, 1),
(1, 'POST', TRUE, 2),
(1, 'DELETE', FALSE, 3),
(1, 'HEAD', FALSE, 4);

INSERT INTO avaliacoes (
    id, curso_id, disciplina_id, autor_id, semestre, docente,
    data_avaliacao, data_elaboracao, tipo, valor,
    qtd_multipla_escolha, qtd_abertas
) VALUES
(1, 1, 1, 2, '2026.2', 'Professor Exemplo', '2026-10-15', '2026-09-08', 'AV1', 10.00, 1, 1);

INSERT INTO avaliacao_questoes (avaliacao_id, questao_id, valor_questao, ordem) VALUES
(1, 1, 5.00, 1),
(1, 2, 5.00, 2);

INSERT INTO templates_avaliacao (id, nome, nome_arquivo) VALUES
(1, 'Modelo Institucional', 'modelo_institucional.html'),
(2, 'Modelo Compacto', 'modelo_compacto.html');
