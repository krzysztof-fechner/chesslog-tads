import os
from dotenv import load_dotenv

load_dotenv()


def normalizuj_adres_bazy(adres):
    if adres and adres.startswith("postgres://"):
        return adres.replace("postgres://", "postgresql://", 1)
    return adres or "sqlite:///chesslog.db"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-sekretny-klucz-chesslog-2026"
    SQLALCHEMY_DATABASE_URI = normalizuj_adres_bazy(os.environ.get("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False