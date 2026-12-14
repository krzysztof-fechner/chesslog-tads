from datetime import date
import click
from app import create_app
from app.extensions import db
from app.models import Otwarcie, Partia, Uzytkownik

app = create_app()


def inicjalizuj_dane_startowe():
    if Uzytkownik.query.first():
        return False

    admin = Uzytkownik(login="admin", email="admin@chesslog.pl", rola="admin", nick_chesscom="MagnusCarlsen")
    admin.ustaw_haslo("Admin123!")

    gracz = Uzytkownik(login="gracz", email="gracz@chesslog.pl", rola="gracz", nick_chesscom="Hikaru")
    gracz.ustaw_haslo("Gracz123!")

    o1 = Otwarcie(kod_eco="B20", nazwa="Obrona Sycylijska", opis="Dynamiczna odpowiedz czarnych na 1.e4.")
    o2 = Otwarcie(kod_eco="D06", nazwa="Gambit Królowej", opis="Klasyczny debiut zamknięty po 1.d4 d5 2.c4.")
    o3 = Otwarcie(kod_eco="C60", nazwa="Partia Hiszpańska", opis="Jeden z najstarszych i najbardziej strategicznych debiutów.")
    o4 = Otwarcie(kod_eco="C00", nazwa="Obrona Francuska", opis="Solidna struktura pionowa po 1.e4 e6.")

    db.session.add_all([admin, gracz, o1, o2, o3, o4])
    db.session.flush()

    partie = [
        Partia(data_partii=date(2026, 11, 10), kolor="biale", wynik="wygrana", liczba_ruchow=34, notatka="Silny atak na skrzydle królewskim.", user_id=gracz.id, otwarcie_id=o3.id),
        Partia(data_partii=date(2026, 11, 14), kolor="czarne", wynik="porazka", liczba_ruchow=28, notatka="Przeoczona taktyka w debiucie.", user_id=gracz.id, otwarcie_id=o1.id),
        Partia(data_partii=date(2026, 11, 20), kolor="biale", wynik="remis", liczba_ruchow=52, notatka="Równa końcówka wieżowa.", user_id=gracz.id, otwarcie_id=o2.id),
        Partia(data_partii=date(2026, 12, 2), kolor="czarne", wynik="wygrana", liczba_ruchow=41, notatka="Kontratak w centrum po przełomie c5.", user_id=gracz.id, otwarcie_id=o4.id),
    ]
    db.session.add_all(partie)
    db.session.commit()
    return True


with app.app_context():
    if not app.config.get("TESTING"):
        db.create_all()
        inicjalizuj_dane_startowe()


@app.cli.command("zasil-baze")
def zasil_baze():
    if inicjalizuj_dane_startowe():
        click.echo("Baza zostala pomyslnie zasilona danymi startowymi.")
    else:
        click.echo("Baza zawiera juz dane.")


if __name__ == "__main__":
    app.run(debug=True)