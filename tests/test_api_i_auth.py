from app.models import Otwarcie, Partia, Uzytkownik
from tests.conftest import zaloguj


def test_haszowanie_hasla_modelu():
    uzytkownik = Uzytkownik(login="tester", email="tester@example.com")
    uzytkownik.ustaw_haslo("TajneHaslo123!")
    assert uzytkownik.haslo_hash != "TajneHaslo123!"
    assert uzytkownik.sprawdz_haslo("TajneHaslo123!") is True
    assert uzytkownik.sprawdz_haslo("ZleHaslo") is False


def test_niezalogowany_dostep_do_panelu_i_api(client):
    odp_panel = client.get("/partie")
    assert odp_panel.status_code == 302
    assert "/konto/logowanie" in odp_panel.headers["Location"]

    odp_api = client.get("/api/v1/partie")
    assert odp_api.status_code == 401
    assert odp_api.get_json()["blad"] == "Wymagane uwierzytelnienie."


def test_logowanie_i_wylogowanie(client):
    odp_bledna = zaloguj(client, "gracz1", "ZleHaslo999!")
    assert "Nieprawidłowy login lub hasło." in odp_bledna.get_data(as_text=True)

    odp_ok = zaloguj(client, "gracz1", "Haslo123!")
    assert odp_ok.status_code == 200
    assert "Zalogowano pomyślnie." in odp_ok.get_data(as_text=True)

    odp_wyloguj = client.post("/konto/wyloguj", follow_redirects=True)
    assert odp_wyloguj.status_code == 200
    assert "Wylogowano z aplikacji." in odp_wyloguj.get_data(as_text=True)


def test_role_admin_vs_gracz_otwarcia(client, app):
    zaloguj(client, "gracz1")
    odp_gracz = client.post(
        "/api/v1/otwarcia",
        json={"kod_eco": "E60", "nazwa": "Obrona Królewsko-Indyjska"},
    )
    assert odp_gracz.status_code == 403

    client.post("/konto/wyloguj")
    zaloguj(client, "admin_test")
    odp_admin = client.post(
        "/api/v1/otwarcia",
        json={"kod_eco": "e60", "nazwa": "Obrona Królewsko-Indyjska", "opis": "1. d4 Sf6 2. c4 g6"},
    )
    assert odp_admin.status_code == 201
    dane = odp_admin.get_json()
    assert dane["kod_eco"] == "E60"


def test_izolacja_danych_miedzy_graczami(client, app):
    with app.app_context():
        partia_gracza2 = Partia.query.filter_by(notatka="Partia testowa gracza 2").first()
        id_cudzej_partii = partia_gracza2.id

    zaloguj(client, "gracz1")
    odp_lista = client.get("/api/v1/partie")
    assert odp_lista.status_code == 200
    dane_listy = odp_lista.get_json()
    assert dane_listy["wszystkie_elementy"] == 1
    assert dane_listy["elementy"][0]["notatka"] == "Partia testowa gracza 1"

    odp_cudza = client.get(f"/api/v1/partie/{id_cudzej_partii}")
    assert odp_cudza.status_code == 403

    odp_usun_cudza = client.delete(f"/api/v1/partie/{id_cudzej_partii}")
    assert odp_usun_cudza.status_code == 403


def test_crud_partii_przez_api_i_walidacja_marshmallow(client, app):
    with app.app_context():
        otwarcie = Otwarcie.query.filter_by(kod_eco="C60").first()
        otwarcie_id = otwarcie.id

    zaloguj(client, "gracz1")

    odp_blad = client.post(
        "/api/v1/partie",
        json={
            "data_partii": "2026-05-12",
            "kolor": "zielone",
            "wynik": "wygrana",
            "liczba_ruchow": -5,
            "otwarcie_id": 99999,
        },
    )
    assert odp_blad.status_code == 400
    szczegoly = odp_blad.get_json()["szczegoly"]
    assert "kolor" in szczegoly
    assert "liczba_ruchow" in szczegoly
    assert "otwarcie_id" in szczegoly

    odp_utworz = client.post(
        "/api/v1/partie",
        json={
            "data_partii": "2026-05-12",
            "kolor": "czarne",
            "wynik": "remis",
            "liczba_ruchow": 48,
            "notatka": "Nowa partia z API",
            "otwarcie_id": otwarcie_id,
        },
    )
    assert odp_utworz.status_code == 201
    utworzona = odp_utworz.get_json()
    nowe_id = utworzona["id"]
    assert utworzona["otwarcie"]["kod_eco"] == "C60"

    odp_edytuj = client.put(
        f"/api/v1/partie/{nowe_id}",
        json={
            "data_partii": "2026-05-12",
            "kolor": "czarne",
            "wynik": "wygrana",
            "liczba_ruchow": 52,
            "notatka": "Zaktualizowana przez PUT",
            "otwarcie_id": otwarcie_id,
        },
    )
    assert odp_edytuj.status_code == 200
    assert odp_edytuj.get_json()["wynik"] == "wygrana"

    odp_usun = client.delete(f"/api/v1/partie/{nowe_id}")
    assert odp_usun.status_code == 204

    odp_po_usunieciu = client.get(f"/api/v1/partie/{nowe_id}")
    assert odp_po_usunieciu.status_code == 404