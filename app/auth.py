from functools import wraps
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from .extensions import db
from .forms import FormularzLogowania, FormularzRejestracji
from .models import Uzytkownik

auth_bp = Blueprint("auth", __name__, url_prefix="/konto")


def wymaga_roli(rola):
    def dekorator(funkcja):
        @wraps(funkcja)
        def opakowana(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.logowanie"))
            if current_user.rola != rola:
                abort(403)
            return funkcja(*args, **kwargs)
        return opakowana
    return dekorator


@auth_bp.route("/logowanie", methods=["GET", "POST"])
def logowanie():
    if current_user.is_authenticated:
        return redirect(url_for("panel.pulpit"))
    form = FormularzLogowania()
    if form.validate_on_submit():
        uzytkownik = Uzytkownik.query.filter_by(login=form.login.data).first()
        if uzytkownik and uzytkownik.sprawdz_haslo(form.haslo.data):
            login_user(uzytkownik)
            flash("Zalogowano pomyślnie.", "success")
            nastepna = request.args.get("next")
            return redirect(nastepna or url_for("panel.pulpit"))
        flash("Nieprawidłowy login lub hasło.", "danger")
    return render_template("auth/logowanie.html", form=form)


@auth_bp.route("/rejestracja", methods=["GET", "POST"])
def rejestracja():
    if current_user.is_authenticated:
        return redirect(url_for("panel.pulpit"))
    form = FormularzRejestracji()
    if form.validate_on_submit():
        uzytkownik = Uzytkownik(
            login=form.login.data,
            email=form.email.data,
            nick_chesscom=form.nick_chesscom.data or None,
            rola="gracz",
        )
        uzytkownik.ustaw_haslo(form.haslo.data)
        db.session.add(uzytkownik)
        db.session.commit()
        flash("Konto zostało utworzone. Możesz się zalogować.", "success")
        return redirect(url_for("auth.logowanie"))
    return render_template("auth/rejestracja.html", form=form)


@auth_bp.route("/wyloguj", methods=["POST"])
@login_required
def wyloguj():
    logout_user()
    flash("Wylogowano z aplikacji.", "info")
    return redirect(url_for("auth.logowanie"))