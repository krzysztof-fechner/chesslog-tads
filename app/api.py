from flask import Blueprint, abort, jsonify, request
from flask_login import current_user, login_required
from marshmallow import ValidationError
from .extensions import csrf, db
from .models import Otwarcie, Partia
from .schemas import OtwarcieSchema, PartiaSchema
from .services import oblicz_statystyki_gracza

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")
csrf.exempt(api_bp)

partia_schema = PartiaSchema()
partie_schema = PartiaSchema(many=True)
otwarcie_schema = OtwarcieSchema()
otwarcia_schema = OtwarcieSchema(many=True)


def pobierz_partie_api(id_partii):
    partia = db.session.get(Partia, id_partii)
    if partia is None:
        abort(404)
    if partia.user_id != current_user.id and current_user.rola != "admin":
        abort(403)
    return partia


@api_bp.route("/partie", methods=["GET"])
@login_required
def pobierz_partie():
    zapytanie = Partia.query.filter_by(user_id=current_user.id)

    kolor = request.args.get("kolor")
    wynik = request.args.get("wynik")
    if kolor in ("biale", "czarne"):
        zapytanie = zapytanie.filter_by(kolor=kolor)
    if wynik in ("wygrana", "remis", "porazka"):
        zapytanie = zapytanie.filter_by(wynik=wynik)

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)
    per_page = max(1, min(per_page, 50))

    paginacja = zapytanie.order_by(Partia.data_partii.desc(), Partia.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "elementy": partie_schema.dump(paginacja.items),
        "strona": paginacja.page,
        "na_strone": paginacja.per_page,
        "wszystkie_elementy": paginacja.total,
        "wszystkie_strony": paginacja.pages,
    }), 200


@api_bp.route("/partie/<int:id_partii>", methods=["GET"])
@login_required
def pobierz_jedna_partie(id_partii):
    partia = pobierz_partie_api(id_partii)
    return jsonify(partia_schema.dump(partia)), 200


@api_bp.route("/partie", methods=["POST"])
@login_required
def utworz_partie():
    dane_wejsciowe = request.get_json(silent=True)
    if not dane_wejsciowe:
        return jsonify({"blad": "Wymagane poprawne ciało żądania w formacie JSON."}), 400

    try:
        zwalidowane = partia_schema.load(dane_wejsciowe)
    except ValidationError as err:
        return jsonify({"blad": "Błąd walidacji danych.", "szczegoly": err.messages}), 400

    nowa_partia = Partia(
        data_partii=zwalidowane["data_partii"],
        otwarcie_id=zwalidowane["otwarcie_id"],
        kolor=zwalidowane["kolor"],
        wynik=zwalidowane["wynik"],
        liczba_ruchow=zwalidowane["liczba_ruchow"],
        notatka=zwalidowane.get("notatka"),
        user_id=current_user.id,
    )
    db.session.add(nowa_partia)
    db.session.commit()
    return jsonify(partia_schema.dump(nowa_partia)), 201


@api_bp.route("/partie/<int:id_partii>", methods=["PUT"])
@login_required
def aktualizuj_partie(id_partii):
    partia = pobierz_partie_api(id_partii)
    dane_wejsciowe = request.get_json(silent=True)
    if not dane_wejsciowe:
        return jsonify({"blad": "Wymagane poprawne ciało żądania w formacie JSON."}), 400

    try:
        zwalidowane = partia_schema.load(dane_wejsciowe)
    except ValidationError as err:
        return jsonify({"blad": "Błąd walidacji danych.", "szczegoly": err.messages}), 400

    partia.data_partii = zwalidowane["data_partii"]
    partia.otwarcie_id = zwalidowane["otwarcie_id"]
    partia.kolor = zwalidowane["kolor"]
    partia.wynik = zwalidowane["wynik"]
    partia.liczba_ruchow = zwalidowane["liczba_ruchow"]
    partia.notatka = zwalidowane.get("notatka")
    db.session.commit()
    return jsonify(partia_schema.dump(partia)), 200


@api_bp.route("/partie/<int:id_partii>", methods=["DELETE"])
@login_required
def usun_partie_api(id_partii):
    partia = pobierz_partie_api(id_partii)
    db.session.delete(partia)
    db.session.commit()
    return "", 204


@api_bp.route("/otwarcia", methods=["GET"])
@login_required
def pobierz_otwarcia_api():
    otwarcia = Otwarcie.query.order_by(Otwarcie.kod_eco).all()
    return jsonify(otwarcia_schema.dump(otwarcia)), 200


@api_bp.route("/otwarcia", methods=["POST"])
@login_required
def utworz_otwarcie_api():
    if current_user.rola != "admin":
        abort(403)

    dane_wejsciowe = request.get_json(silent=True)
    if not dane_wejsciowe:
        return jsonify({"blad": "Wymagane poprawne ciało żądania w formacie JSON."}), 400

    try:
        zwalidowane = otwarcie_schema.load(dane_wejsciowe)
    except ValidationError as err:
        return jsonify({"blad": "Błąd walidacji danych.", "szczegoly": err.messages}), 400

    nowe_otwarcie = Otwarcie(
        kod_eco=zwalidowane["kod_eco"].upper(),
        nazwa=zwalidowane["nazwa"],
        opis=zwalidowane.get("opis"),
    )
    db.session.add(nowe_otwarcie)
    db.session.commit()
    return jsonify(otwarcie_schema.dump(nowe_otwarcie)), 201


@api_bp.route("/statystyki", methods=["GET"])
@login_required
def pobierz_statystyki_api():
    partie = Partia.query.filter_by(user_id=current_user.id).all()
    statystyki = oblicz_statystyki_gracza(partie)
    return jsonify(statystyki), 200