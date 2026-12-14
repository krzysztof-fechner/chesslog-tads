from flask import Flask, jsonify, redirect, request, url_for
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

    @login_manager.unauthorized_handler
    def nieautoryzowany_dostep():
        if request.path.startswith("/api/"):
            return jsonify({"blad": "Wymagane uwierzytelnienie."}), 401
        return redirect(url_for("auth.logowanie"))

    app.jinja_env.filters["wynik_pl"] = formatuj_wynik

    from . import models
    from .api import api_bp
    from .auth import auth_bp
    from .errors import zarejestruj_bledy
    from .panel import panel_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(panel_bp)
    app.register_blueprint(api_bp)
    zarejestruj_bledy(app)

    return app