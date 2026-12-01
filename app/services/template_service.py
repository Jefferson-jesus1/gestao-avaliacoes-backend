"""Templates declarativos, sem execução de código, HTML externo ou recursos remotos."""
from contextlib import contextmanager
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import tempfile
from flask import current_app
from filelock import FileLock
from app.extensions import db
from app.models import TemplateAvaliacao
from app.repositories.domain_repository import DomainRepository as Repo, serialize
from app.services.catalog_service import admin
from app.utils.api import fields, require, text, ApiError

MARKERS = {'cabecalho', 'curso', 'disciplina', 'docente', 'semestre', 'tipo', 'data_avaliacao', 'data_elaboracao', 'valor', 'questoes'}
REQUIRED = MARKERS - {'cabecalho'}


class TemplateParser(HTMLParser):
    """Gramática deliberadamente pequena: blocos e texto; sem CSS/URL/Jinja."""
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.blocks, self.stack, self.parts, self.align = [], [], [], 'left'
        self.feed(content)
        self.close()
        require(not self.stack, 'Tags do template não fechadas.')

    def handle_starttag(self, tag, attrs):
        require(tag in {'h1', 'h2', 'p', 'b', 'i', 'br', 'hr', 'pagebreak'}, 'Tag não permitida no template: ' + tag)
        require(not attrs or (tag in {'h1', 'h2', 'p'} and len(attrs) == 1 and attrs[0][0] == 'align' and attrs[0][1] in {'left', 'center', 'right'}), 'Atributos de template inválidos.')
        if tag in {'hr', 'pagebreak'}:
            require(not self.stack, 'Separador deve estar fora de parágrafos.')
            self.blocks.append((tag, '', 'left'))
        elif tag == 'br':
            require(bool(self.stack), 'br deve estar dentro de parágrafo.')
            self.parts.append('\n')
        elif tag in {'b', 'i'}:
            require(bool(self.stack), 'Ênfase deve estar em um parágrafo.')
            self.stack.append(tag)  # Renderizador usa texto escapado; ênfase não executa marcação.
        else:
            require(not self.stack, 'Parágrafos não podem ser aninhados.')
            self.stack.append(tag)
            self.parts = []
            self.align = dict(attrs).get('align', 'left')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in {'br', 'hr', 'pagebreak'}:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        require(bool(self.stack) and self.stack[-1] == tag, 'Fechamento inválido: ' + tag)
        self.stack.pop()
        if not self.stack:
            self.blocks.append((tag, ''.join(self.parts), self.align))

    def handle_data(self, data):
        require(bool(self.stack) or not data.strip(), 'Texto deve estar em h1, h2 ou p.')
        if self.stack:
            self.parts.append(data)

    def handle_comment(self, data):
        raise ApiError('Comentários não são permitidos no template.')

    def handle_decl(self, decl):
        raise ApiError('Declarações não são permitidas.')

    def handle_pi(self, data):
        raise ApiError('Instruções não são permitidas.')


class TemplateService:
    @staticmethod
    def validate(content):
        content = text(content, 'conteudo', 30000)
        require('{%' not in content and '{#' not in content, 'Expressões de código não são permitidas.')
        tokens = re.findall(r'{{(.*?)}}', content, flags=re.S)
        require(all(token in MARKERS for token in tokens), 'Marcador desconhecido ou expressão inválida.')
        require(REQUIRED <= set(tokens), 'Inclua todos os marcadores obrigatórios: ' + ', '.join(sorted(REQUIRED)))
        require(tokens.count('questoes') == 1, '{{questoes}} deve aparecer uma vez.')
        remainder = re.sub(r'{{.*?}}', '', content, flags=re.S)
        require('{{' not in remainder and '}}' not in remainder, 'Marcadores malformados.')
        parsed = TemplateParser(content)
        require(any(value == '{{questoes}}' and tag == 'p' for tag, value, align in parsed.blocks), 'Use <p>{{questoes}}</p> isolado.')
        return content

    @staticmethod
    def path(name):
        require(isinstance(name, str) and len(name) <= 255 and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*\.html', name), 'nome_arquivo inválido; use nome simples terminado em .html.')
        directory = Path(current_app.config['TEMPLATE_DIR']).resolve()
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / name
        require(not path.is_symlink(), 'Links simbólicos não são permitidos.', 409)
        return path

    @staticmethod
    @contextmanager
    def lock():
        directory = Path(current_app.config['TEMPLATE_DIR'])
        directory.mkdir(parents=True, exist_ok=True)
        # Lock entre processos, inclusive Windows. Engloba arquivo + commit + compensação.
        with FileLock(str(directory / '.templates.lock'), timeout=20):
            yield

    @staticmethod
    def atomic_write(path, content):
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.template-')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as file:
                file.write(content)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    @staticmethod
    def read(obj):
        path = TemplateService.path(obj.nome_arquivo)
        require(path.is_file(), 'Arquivo de template ausente; admin deve repará-lo.', 409)
        content = path.read_text(encoding='utf-8')
        TemplateService.validate(content)
        return content

    @staticmethod
    def write(data, id=None):
        admin()
        fields(data, ['nome', 'nome_arquivo', 'conteudo'])
        with TemplateService.lock():
            obj = Repo.get(TemplateAvaliacao, id, lock=True) if id else TemplateAvaliacao()
            name = text(data.get('nome', obj.nome), 'nome')
            filename = data.get('nome_arquivo', obj.nome_arquivo)
            path = TemplateService.path(filename)
            oldpath = TemplateService.path(obj.nome_arquivo) if id else None
            content = TemplateService.validate(data['conteudo'] if 'conteudo' in data else TemplateService.read(obj) if id else None)
            duplicate = db.session.scalar(db.select(TemplateAvaliacao.id).where(
                ((TemplateAvaliacao.nome == name) | (TemplateAvaliacao.nome_arquivo == filename)),
                TemplateAvaliacao.id != (id or 0)).limit(1))
            require(duplicate is None, 'Nome ou arquivo já cadastrado.', 409)
            require(not path.exists() or path == oldpath, 'Arquivo já existe no diretório.', 409)
            previous = path.read_text(encoding='utf-8') if path.exists() else None
            try:
                TemplateService.atomic_write(path, content)
                obj.nome, obj.nome_arquivo = name, filename
                Repo.save(obj)
            except Exception:
                db.session.rollback()
                if previous is None:
                    path.unlink(missing_ok=True)
                else:
                    TemplateService.atomic_write(path, previous)
                raise
            if oldpath and oldpath != path:
                oldpath.unlink(missing_ok=True)
            return serialize(obj)

    @staticmethod
    def delete(id):
        admin()
        with TemplateService.lock():
            obj = Repo.get(TemplateAvaliacao, id, lock=True)
            path = TemplateService.path(obj.nome_arquivo)
            # Mantém arquivo até commit; falha de banco preserva estado anterior.
            db.session.delete(obj)
            db.session.commit()
            path.unlink(missing_ok=True)
        return {'mensagem': 'Template removido.'}
