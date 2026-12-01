from datetime import timedelta
import os
from pathlib import Path
from urllib.parse import quote_plus


class Config:
    @staticmethod
    def database_uri() -> str:
        required = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
        missing = [key for key in required if not os.getenv(key)]
        if missing:
            raise RuntimeError(
                "Variáveis de ambiente obrigatórias ausentes: " + ", ".join(missing)
            )

        host = os.environ["DB_HOST"]
        port = os.environ["DB_PORT"]
        name = os.environ["DB_NAME"]
        user = os.environ["DB_USER"]
        password = os.environ["DB_PASSWORD"]
        return f"mysql+pymysql://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{name}?charset=utf8mb4"

    TEMPLATE_DIR = os.getenv('TEMPLATE_DIR') or str(Path(__file__).resolve().parents[1] / 'templates_avaliacao')
    MAX_CONTENT_LENGTH = 1024 * 1024
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_SECONDS", "3600")))
    DEFAULT_RESET_PASSWORD = os.getenv("DEFAULT_RESET_PASSWORD")

    @classmethod
    def validate(cls) -> None:
        if not cls.JWT_SECRET_KEY:
            raise RuntimeError("Variável de ambiente JWT_SECRET_KEY é obrigatória.")
        if not cls.DEFAULT_RESET_PASSWORD:
            raise RuntimeError("Variável de ambiente DEFAULT_RESET_PASSWORD é obrigatória.")
        cls.SQLALCHEMY_DATABASE_URI = cls.database_uri()
