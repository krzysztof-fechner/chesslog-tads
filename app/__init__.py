from flask import Flask
from .config import Config
from .extensions import csrf, db, login_manager, migrate


def create_app(klasa_konfiguracji=Config):
    app = Flask(__name__)
    app.config.from_object(klasa_konfiguracji)

    app.json.ensure_ascii = False

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from . import models

    return app