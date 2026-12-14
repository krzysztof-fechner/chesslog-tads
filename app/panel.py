from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from .extensions import db
from .forms import FormularzOtwarcia, FormularzPartii
from .models import Otwarcie, Partia
from .services import (
    analizuj_partie_chesscom,
    oblicz_statystyki_gracza,
    pobierz_ranking_chesscom,
)

panel_bp = Blueprint("panel", __name__)


def pobierz_partie_wlasciciela(id_partii):
    partia = db.session.get(Partia, id_partii)
    if partia is None:
        abort(404)
    if partia.user_id != current_user.id and current_user.rola != "admin":
        abort(403)
    return partia


@panel_bp.route("/")
@login_required
def pulpit():
    partie = (
        Partia.query.filter_by(user_id=current_user.id)
        .order_by(Partia.data_partii.desc(), Partia.id.desc())
        .all()
    )
    statystyki = oblicz_statystyki_gracza(partie)
    szukany_nick = (request.args.get("nick") or "").strip()
    try:
        wybrany_limit = int(request.args.get("limit", 50))
    except ValueError:
        wybrany_limit = 50
    if wybrany_limit not in (50, 150, 300):
        wybrany_limit = 50

    ranking_chesscom = pobierz_ranking_chesscom(szukany_nick)
    analiza_chesscom = (
        analizuj_partie_chesscom(szukany_nick, limit=wybrany_limit)
        if ranking_chesscom.get("status") == "ok"
        else {"status": "brak"}
    )

    return render_template(
        "panel/pulpit.html",
        partie=partie,
        statystyki=statystyki,
        ranking_chesscom=ranking_chesscom,
        analiza_chesscom=analiza_chesscom,
        szukany_nick=szukany_nick,
        wybrany_limit=wybrany_limit,
    )


@panel_bp.route("/partie")
@login_required
def lista_partii():
    zapytanie = Partia.query.filter_by(user_id=current_user.id)
    kolor = request.args.get("kolor")
    wynik = request.args.get("wynik")
    if kolor in ("biale", "czarne"):
        zapytanie = zapytanie.filter_by(kolor=kolor)
    if wynik in ("wygrana", "remis", "porazka"):
        zapytanie = zapytanie.filter_by(wynik=wynik)
    partie = zapytanie.order_by(Partia.data_partii.desc(), Partia.id.desc()).all()
    return render_template("panel/partie.html", partie=partie, wybrany_kolor=kolor, wybrany_wynik=wynik)


@panel_bp.route("/partie/nowa", methods=["GET", "POST"])
@login_required
def nowa_partia():
    form = FormularzPartii()
    form.otwarcie_id.choices = [(o.id, f"{o.kod_eco} - {o.nazwa}") for o in Otwarcie.query.order_by(Otwarcie.kod_eco).all()]
    if form.validate_on_submit():
        partia = Partia(
            data_partii=form.data_partii.data,
            otwarcie_id=form.otwarcie_id.data,
            kolor=form.kolor.data,
            wynik=form.wynik.data,
            liczba_ruchow=form.liczba_ruchow.data,
            notatka=form.notatka.data,
            user_id=current_user.id,
            przebieg_pgn=form.przebieg_pgn.data
        )
        db.session.add(partia)
        db.session.commit()
        flash("Nowa partia została dodana do dziennika.", "success")
        return redirect(url_for("panel.lista_partii"))
    return render_template("panel/formularz_partii.html", form=form, tytul="Dodaj nową partię")


@panel_bp.route("/partie/<int:id_partii>/edytuj", methods=["GET", "POST"])
@login_required
def edytuj_partie(id_partii):
    partia = pobierz_partie_wlasciciela(id_partii)
    form = FormularzPartii(obj=partia)
    form.otwarcie_id.choices = [(o.id, f"{o.kod_eco} - {o.nazwa}") for o in Otwarcie.query.order_by(Otwarcie.kod_eco).all()]
    if form.validate_on_submit():
        partia.data_partii = form.data_partii.data
        partia.otwarcie_id = form.otwarcie_id.data
        partia.kolor = form.kolor.data
        partia.wynik = form.wynik.data
        partia.liczba_ruchow = form.liczba_ruchow.data
        partia.notatka = form.notatka.data
        partia.przebieg_pgn = form.przebieg_pgn.data
        db.session.commit()
        flash("Zmiany w partii zostały zapisane.", "success")
        return redirect(url_for("panel.lista_partii"))
    return render_template("panel/formularz_partii.html", form=form, tytul="Edytuj partię")


@panel_bp.route("/partie/<int:id_partii>/usun", methods=["POST"])
@login_required
def usun_partie(id_partii):
    partia = pobierz_partie_wlasciciela(id_partii)
    db.session.delete(partia)
    db.session.commit()
    flash("Partia została usunięta.", "info")
    return redirect(url_for("panel.lista_partii"))


@panel_bp.route("/otwarcia", methods=["GET", "POST"])
@login_required
def lista_otwarc():
    form = FormularzOtwarcia()
    if form.validate_on_submit():
        if current_user.rola != "admin":
            abort(403)
        otwarcie = Otwarcie(
            kod_eco=form.kod_eco.data.upper(),
            nazwa=form.nazwa.data,
            opis=form.opis.data,
        )
        db.session.add(otwarcie)
        db.session.commit()
        flash("Dodano nowe otwarcie szachowe.", "success")
        return redirect(url_for("panel.lista_otwarc"))
    otwarcia = Otwarcie.query.order_by(Otwarcie.kod_eco).all()
    return render_template("panel/otwarcia.html", otwarcia=otwarcia, form=form)