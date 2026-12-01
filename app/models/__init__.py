from app.models.course import Curso
from app.models.discipline import Disciplina
from app.models.evaluation import Avaliacao, AvaliacaoQuestao
from app.models.question import OpcaoQuestao, Questao
from app.models.template import TemplateAvaliacao
from app.models.user import Usuario

__all__ = [
    "Usuario",
    "Curso",
    "Disciplina",
    "Questao",
    "OpcaoQuestao",
    "Avaliacao",
    "AvaliacaoQuestao",
    "TemplateAvaliacao",
]
