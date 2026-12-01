from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path
import re
import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, PageBreak
from flask import g
from app.models import TemplateAvaliacao
from app.repositories.domain_repository import DomainRepository as Repo
from app.services.evaluation_service import EvaluationService
from app.services.template_service import TemplateService, TemplateParser
from app.utils.api import integer, require


class PdfService:
    @staticmethod
    def generate(id, template_id):
        evaluation = EvaluationService.visible(id)
        require(g.usuario.id == evaluation.autor_id and g.usuario.tipo == 'autor', 'Somente o próprio autor pode gerar o PDF.', 403)
        template = Repo.get(TemplateAvaliacao, integer(template_id, 'template_id'))
        with TemplateService.lock():
            content = TemplateService.read(template)
        # Fonte TTF distribuída pelo ReportLab: acentos sem dependência do SO.
        if 'TDE' not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont('TDE', str(Path(reportlab.__file__).parent / 'fonts' / 'Vera.ttf')))
        styles = getSampleStyleSheet()
        for style in styles.byName.values():
            style.fontName = 'TDE'
        styles['BodyText'].leading = 15
        styles['BodyText'].spaceAfter = 8
        values = {
            'cabecalho': 'Gestão de Avaliações', 'curso': evaluation.curso.nome,
            'disciplina': evaluation.disciplina.nome, 'docente': evaluation.docente,
            'semestre': evaluation.semestre, 'tipo': evaluation.tipo,
            'data_avaliacao': evaluation.data_avaliacao.isoformat(),
            'data_elaboracao': evaluation.data_elaboracao.isoformat(), 'valor': format(evaluation.valor, '.2f')}
        story = []

        def paragraph(value, style='BodyText', align='left'):
            selected = ParagraphStyle('bloco', parent=styles[style], alignment={'left': TA_LEFT, 'center': TA_CENTER, 'right': TA_RIGHT}[align], splitLongWords=True)
            story.append(Paragraph(escape(value).replace('\n', '<br/>'), selected))

        for tag, value, align in TemplateParser(content).blocks:
            if value == '{{questoes}}':
                for association in sorted(evaluation.questoes, key=lambda item: item.ordem):
                    question = association.questao
                    paragraph(f'{association.ordem}. ({association.valor_questao:.2f} pontos) {question.descricao}')
                    if question.tipo == 'multipla_escolha':
                        for n, option in enumerate(sorted(question.opcoes, key=lambda item: item.ordem)):
                            paragraph(f'({chr(97+n)}) {option.texto}')
                    else:
                        for _ in range(5):
                            story.append(Spacer(1, 18))
                            story.append(HRFlowable(width='100%', thickness=.3, color=colors.grey))
                    story.append(Spacer(1, 14))
            elif tag == 'hr':
                story.append(HRFlowable(width='100%', thickness=1, color=colors.darkblue))
                story.append(Spacer(1, 12))
            elif tag == 'pagebreak':
                story.append(PageBreak())
            else:
                substituted = re.sub(r'{{([a-z_]+)}}', lambda match: values[match[1]], value)
                paragraph(substituted, {'h1': 'Title', 'h2': 'Heading2', 'p': 'BodyText'}[tag], align)
        output = BytesIO()

        def footer(canvas, doc):
            canvas.setFont('TDE', 9)
            canvas.drawRightString(A4[0] - 42, 24, f'Página {doc.page}')

        SimpleDocTemplate(output, pagesize=A4, leftMargin=42, rightMargin=42, topMargin=40, bottomMargin=42,
                          title=f'Avaliação {evaluation.tipo}', author=evaluation.docente).build(story, onFirstPage=footer, onLaterPages=footer)
        return {'nome': f'avaliacao_{id}.pdf', 'mime': 'application/pdf', 'conteudo_base64': b64encode(output.getvalue()).decode('ascii')}
