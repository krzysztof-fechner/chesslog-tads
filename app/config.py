import os
from dotenv import load_dotenv

load_dotenv()


def pobierz_uri_bazy():
    uri = os.environ.get("DATABASE_URL")
    if uri:
        if uri.startswith("postgres://"):
            return uri.replace("postgres://", "postgresql://", 1)
        return uri
    return "sqlite:///chesslog.db"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "lokalny-klucz-deweloperski-zmien-na-produkcji")
    SQLALCHEMY_DATABASE_URI = pobierz_uri_bazy()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True 