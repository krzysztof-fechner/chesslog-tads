from flask import jsonify, render_template, request


def czy_zapytanie_api():
    return request.path.startswith("/api/")


def zarejestruj_bledy(app):
    @app.errorhandler(403)
    def brak_dostepu(blad):
        if czy_zapytanie_api():
            return jsonify({"blad": "Brak uprawnień do tego zasobu."}), 403
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def nie_znaleziono(blad):
        if czy_zapytanie_api():
            return jsonify({"blad": "Nie znaleziono żądanego zasobu."}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def blad_serwera(blad):
        if czy_zapytanie_api():
            return jsonify({"blad": "Wewnętrzny błąd serwera."}), 500
        return render_template("errors/500.html"), 500