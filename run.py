from datetime import date
import click
from app import create_app
from app.eco_dane import OFICJALNE_OTWARCIA_ECO
from app.extensions import db
from app.models import Otwarcie, Partia, Uzytkownik
from sqlalchemy import inspect, text

app = create_app()


def uzupelnij_katalog_eco():
    istniejace_kody = {kod for (kod,) in db.session.query(Otwarcie.kod_eco).all()}
    nowe_otwarcia = [
        Otwarcie(kod_eco=kod, nazwa=nazwa, opis=opis)
        for kod, nazwa, opis in OFICJALNE_OTWARCIA_ECO
        if kod not in istniejace_kody
    ]
    if nowe_otwarcia:
        db.session.add_all(nowe_otwarcia)
        db.session.commit()
    return len(nowe_otwarcia)


def inicjalizuj_dane_startowe():
    uzupelnij_katalog_eco()

    if Uzytkownik.query.first():
        return False

    admin = Uzytkownik(login="admin", email="admin@chesslog.pl", rola="admin", nick_chesscom="MagnusCarlsen")
    admin.ustaw_haslo("Admin123!")

    gracz = Uzytkownik(login="gracz", email="gracz@chesslog.pl", rola="gracz", nick_chesscom="Hikaru")
    gracz.ustaw_haslo("Gracz123!")

    o1 = Otwarcie.query.filter_by(kod_eco="B20").first()
    o2 = Otwarcie.query.filter_by(kod_eco="D06").first()
    o3 = Otwarcie.query.filter_by(kod_eco="C60").first()
    o4 = Otwarcie.query.filter_by(kod_eco="C00").first()

    db.session.add_all([admin, gracz])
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
        inspektor = inspect(db.engine)
        kolumny_partie = [k["name"] for k in inspektor.get_columns("partie")]
        if "przebieg_pgn" not in kolumny_partie:
            db.session.execute(text("ALTER TABLE partie ADD COLUMN przebieg_pgn TEXT"))
            db.session.commit()
        inicjalizuj_dane_startowe()


@app.cli.command("zasil-baze")
def zasil_baze():
    if inicjalizuj_dane_startowe():
        click.echo("Baza zostala pomyslnie zasilona danymi startowymi i katalogiem ECO.")
    else:
        click.echo("Baza zawiera juz uzytkownikow — katalog ECO zostal zaktualizowany.")


if __name__ == "__main__":
    app.run(debug=True)