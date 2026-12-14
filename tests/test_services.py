from datetime import date
from types import SimpleNamespace
from unittest.mock import patch
import requests
from app.services import oblicz_statystyki_gracza, pobierz_ranking_chesscom


def test_oblicz_statystyki_pusta_lista():
    wynik = oblicz_statystyki_gracza([])
    assert wynik["liczba_partii"] == 0
    assert wynik["winrate"] == 0.0
    assert wynik["winrate_biale"] == 0.0
    assert wynik["winrate_czarne"] == 0.0
    assert wynik["srednia_ruchow"] == 0.0
    assert wynik["wykres_etykiety"] == []
    assert wynik["wykres_wartosci"] == []


def test_oblicz_statystyki_kilka_partii():
    otwarcie_a = SimpleNamespace(kod_eco="B20", nazwa="Obrona Sycylijska")
    otwarcie_b = SimpleNamespace(kod_eco="C60", nazwa="Partia Hiszpańska")

    partie = [
        SimpleNamespace(
            data_partii=date(2026, 5, 1),
            kolor="biale",
            wynik="wygrana",
            liczba_ruchow=30,
            otwarcie=otwarcie_a,
        ),
        SimpleNamespace(
            data_partii=date(2026, 5, 2),
            kolor="biale",
            wynik="porazka",
            liczba_ruchow=40,
            otwarcie=otwarcie_a,
        ),
        SimpleNamespace(
            data_partii=date(2026, 5, 3),
            kolor="czarne",
            wynik="wygrana",
            liczba_ruchow=50,
            otwarcie=otwarcie_b,
        ),
    ]

    wynik = oblicz_statystyki_gracza(partie)
    assert wynik["liczba_partii"] == 3
    assert wynik["wygrane"] == 2
    assert wynik["porazki"] == 1
    assert wynik["remisy"] == 0
    assert wynik["winrate"] == 66.7
    assert wynik["winrate_biale"] == 50.0
    assert wynik["winrate_czarne"] == 100.0
    assert wynik["srednia_ruchow"] == 40.0
    assert len(wynik["wykres_etykiety"]) == 2


def test_pobierz_ranking_chesscom_pusty_nick():
    wynik = pobierz_ranking_chesscom("   ")
    assert wynik["status"] == "nie_znaleziono"


@patch("app.services.requests.get")
def test_pobierz_ranking_chesscom_sukces(mock_get):
    mock_odpowiedz = SimpleNamespace(
        status_code=200,
        raise_for_status=lambda: None,
        json=lambda: {
            "chess_rapid": {"last": {"rating": 2850}},
            "chess_blitz": {"last": {"rating": 3290}},
            "chess_bullet": {"last": {"rating": 3340}},
        },
    )
    mock_get.return_value = mock_odpowiedz

    wynik = pobierz_ranking_chesscom("Hikaru")
    assert wynik["status"] == "ok"
    assert wynik["nick"] == "Hikaru"
    assert wynik["rapid"] == 2850
    assert wynik["blitz"] == 3290
    assert wynik["bullet"] == 3340
    mock_get.assert_called_once()


@patch("app.services.requests.get")
def test_pobierz_ranking_chesscom_nie_znaleziono_404(mock_get):
    mock_get.return_value = SimpleNamespace(status_code=404)

    wynik = pobierz_ranking_chesscom("nieistniejacy_gracz_xyz")
    assert wynik["status"] == "nie_znaleziono"


@patch("app.services.requests.get")
def test_pobierz_ranking_chesscom_blad_sieci(mock_get):
    mock_get.side_effect = requests.RequestException("Brak połączenia")

    wynik = pobierz_ranking_chesscom("Hikaru")
    assert wynik["status"] == "blad_polaczenia"