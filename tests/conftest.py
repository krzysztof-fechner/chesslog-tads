from datetime import date
import re
import pytest
from app import create_app
from app.config import Config
from app.extensions import db
from app.models import Otwarcie, Partia, Uzytkownik


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "klucz-testowy-pytest"


@pytest.fixture
def app():
    aplikacja = create_app(TestConfig)
    aplikacja.config["WTF_CSRF_ENABLED"] = False
    with aplikacja.app_context():
        db.create_all()

        admin = Uzytkownik(login="admin_test", email="admin@test.pl", rola="admin")
        admin.ustaw_haslo("Haslo123!")

        gracz1 = Uzytkownik(login="gracz1", email="gracz1@test.pl", rola="gracz", nick_chesscom="Hikaru")
        gracz1.ustaw_haslo("Haslo123!")

        gracz2 = Uzytkownik(login="gracz2", email="gracz2@test.pl", rola="gracz")
        gracz2.ustaw_haslo("Haslo123!")

        otwarcie1 = Otwarcie(kod_eco="B20", nazwa="Obrona Sycylijska", opis="1. e4 c5")
        otwarcie2 = Otwarcie(kod_eco="C60", nazwa="Partia Hiszpańska", opis="1. e4 e5 2. Sf3 Sc6 3. Gb5")

        db.session.add_all([admin, gracz1, gracz2, otwarcie1, otwarcie2])
        db.session.commit()

        partia_g1 = Partia(
            data_partii=date(2026, 5, 10),
            kolor="biale",
            wynik="wygrana",
            liczba_ruchow=32,
            notatka="Partia testowa gracza 1",
            user_id=gracz1.id,
            otwarcie_id=otwarcie1.id,
        )
        partia_g2 = Partia(
            data_partii=date(2026, 5, 11),
            kolor="czarne",
            wynik="porazka",
            liczba_ruchow=41,
            notatka="Partia testowa gracza 2",
            user_id=gracz2.id,
            otwarcie_id=otwarcie2.id,
        )
        db.session.add_all([partia_g1, partia_g2])
        db.session.commit()

        yield aplikacja

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def zaloguj(client, login, haslo="Haslo123!"):
    strona = client.get("/konto/logowanie").get_data(as_text=True)
    dopasowanie = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', strona)
    dane = {"login": login, "haslo": haslo, "zaloguj": "Zaloguj się"}
    if dopasowanie:
        dane["csrf_token"] = dopasowanie.group(1)
    return client.post(
        "/konto/logowanie",
        data=dane,
        follow_redirects=True,
    )