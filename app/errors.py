from flask import jsonify, render_template, request


def zarejestruj_bledy(app):
    @app.errorhandler(403)
    def blad_403(blad):
        if request.path.startswith("/api/"):
            return jsonify({"blad": "Brak uprawnień", "kod": 403}), 403
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def blad_404(blad):
        if request.path.startswith("/api/"):
            return jsonify({"blad": "Nie znaleziono zasobu", "kod": 404}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def blad_500(blad):
        if request.path.startswith("/api/"):
            return jsonify({"blad": "Wewnętrzny błąd serwera", "kod": 500}), 500
        return render_template("errors/500.html"), 500