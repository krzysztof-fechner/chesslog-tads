from flask import Flask
from .config import Config
from .extensions import csrf, db, login_manager, migrate


def formatuj_wynik(wartosc):
    mapa = {"wygrana": "Wygrana", "remis": "Remis", "porazka": "Porażka"}
    return mapa.get(wartosc, wartosc)


def create_app(klasa_konfiguracji=Config):
    app = Flask(__name__)
    app.config.from_object(klasa_konfiguracji)

    app.json.ensure_ascii = False

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.jinja_env.filters["wynik_pl"] = formatuj_wynik

    from . import models
    from .auth import auth_bp
    from .errors import zarejestruj_bledy
    from .panel import panel_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(panel_bp)
    zarejestruj_bledy(app)

    return app