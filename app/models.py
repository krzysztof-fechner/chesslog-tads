from datetime import date
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db, login_manager


class Uzytkownik(UserMixin, db.Model):
    __tablename__ = "uzytkownicy"

    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    haslo_hash = db.Column(db.String(256), nullable=False)
    rola = db.Column(db.String(20), nullable=False, default="gracz")
    nick_chesscom = db.Column(db.String(64), nullable=True)

    partie = db.relationship("Partia", back_populates="gracz", cascade="all, delete-orphan")

    def ustaw_haslo(self, haslo):
        self.haslo_hash = generate_password_hash(haslo)

    def sprawdz_haslo(self, haslo):
        return check_password_hash(self.haslo_hash, haslo)


@login_manager.user_loader
def zaladuj_uzytkownika(id_uzytkownika):
    return db.session.get(Uzytkownik, int(id_uzytkownika))


class Otwarcie(db.Model):
    __tablename__ = "otwarcia"

    id = db.Column(db.Integer, primary_key=True)
    kod_eco = db.Column(db.String(10), unique=True, nullable=False)
    nazwa = db.Column(db.String(120), nullable=False)
    opis = db.Column(db.Text, nullable=True)

    partie = db.relationship("Partia", back_populates="otwarcie")


class Partia(db.Model):
    __tablename__ = "partie"

    id = db.Column(db.Integer, primary_key=True)
    data_partii = db.Column(db.Date, nullable=False, default=date.today)
    kolor = db.Column(db.String(10), nullable=False)
    wynik = db.Column(db.String(10), nullable=False)
    liczba_ruchow = db.Column(db.Integer, nullable=False)
    przebieg_pgn = db.Column(db.Text, nullable=True)
    notatka = db.Column(db.Text, nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey("uzytkownicy.id"), nullable=False)
    otwarcie_id = db.Column(db.Integer, db.ForeignKey("otwarcia.id"), nullable=False)

    gracz = db.relationship("Uzytkownik", back_populates="partie")
    otwarcie = db.relationship("Otwarcie", back_populates="partie")