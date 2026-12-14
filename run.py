from datetime import date, timedelta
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


def generuj_partie_demonstracyjne(gracz_id):
    szablony_partii = [
        ("B20", "czarne", "wygrana", 36, 1, "Agresywny wariant sycylijski z kontratakiem na skrzydle hetmańskim.", "1. e4 c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6 5. Nc3 a6"),
        ("C60", "biale", "wygrana", 34, 2, "Silny atak na skrzydle królewskim po roszadzie.", "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O"),
        ("D06", "biale", "remis", 52, 3, "Równa końcówka wieżowa z symetryczną strukturą pionów.", "1. d4 d5 2. c4 c6 3. Nf3 Nf6 4. Nc3 dxc4"),
        ("C00", "czarne", "wygrana", 41, 4, "Kontratak w centrum po przełomie c5 i f6.", "1. e4 e6 2. d4 d5 3. Nc3 Bb4 4. e5 c5"),
        ("B20", "biale", "porazka", 29, 5, "Zbyt wolny rozwój figur w otwartej Sycylijce.", ""),
        ("C60", "czarne", "wygrana", 44, 6, "Solidna obrona i wykorzystanie słabości na polu d4.", ""),
        ("B10", "czarne", "wygrana", 38, 7, "Obrona Caro-Kann — bardzo pewna struktura pionowa.", "1. e4 c6 2. d4 d5 3. Nc3 dxe4 4. Nxe4 Bf5"),
        ("E60", "czarne", "porazka", 31, 8, "Obrona królewsko-indyjska — przeoczony atak białych na skrzydle hetmańskim.", ""),
        ("C50", "biale", "wygrana", 27, 9, "Partia włoska z szybkim naciskiem na punkt f7.", "1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. c3 Nf6 5. d3"),
        ("A20", "biale", "wygrana", 46, 10, "Partia angielska — długie manewrowanie i przewaga przestrzeni.", ""),
        ("B20", "czarne", "wygrana", 33, 12, "Szybka taktyka na przekątnej a7-g1.", ""),
        ("D30", "biale", "wygrana", 39, 13, "Nieprzyjęty gambit hetmański — atak mniejszościowy.", ""),
        ("C60", "biale", "remis", 49, 14, "Wymiana większości figur lekkich i remis przez powtórzenie posunięć.", ""),
        ("B10", "biale", "porazka", 42, 15, "Przegrana końcówka skoczkowa po błędzie w niedoczasie.", ""),
        ("C00", "czarne", "porazka", 26, 16, "Zablokowane skrzydło królewskie i mat na h7.", ""),
        ("B20", "czarne", "remis", 55, 18, "Obrona trudnej pozycji z pionem mniej w końcówce wieżowej.", ""),
        ("C50", "biale", "wygrana", 32, 19, "Dobrze przeprowadzony przełom d4 w centrum.", ""),
        ("D06", "czarne", "porazka", 35, 20, "Zbyt pasywna gra czarnymi w debiucie.", ""),
        ("E60", "czarne", "wygrana", 47, 21, "Książkowy atak pionowy f5-f4 przeciwko roszadzie białych.", ""),
        ("A20", "biale", "remis", 61, 22, "Bardzo długa partia pozycyjna bez rozstrzygnięcia.", ""),
        ("B20", "biale", "wygrana", 30, 24, "Skuteczny wariant z fianchetto gońca na g2.", ""),
        ("C60", "czarne", "porazka", 28, 25, "Przeoczona widełka skoczkiem na c7.", ""),
        ("B10", "czarne", "wygrana", 40, 26, "Cierpliwa gra w Caro-Kann i wygrana końcówka gońców.", ""),
        ("C00", "biale", "wygrana", 37, 28, "Przewaga przestrzeni po ruchu e5 utrzymała się do końca.", ""),
        ("D30", "biale", "wygrana", 34, 29, "Wykorzystanie izolowanego piona hetmańskiego przeciwnika.", ""),
        ("C50", "czarne", "porazka", 24, 30, "Szybka strata jakości w grze środkowej.", ""),
        ("B20", "czarne", "wygrana", 43, 32, "Świetna koordynacja wież na otwartej linii c.", ""),
        ("C60", "biale", "wygrana", 35, 33, "Klasyczny manewr skoczka Nb1-d2-f1-g3.", ""),
        ("D06", "biale", "wygrana", 45, 35, "Przejście do wygranej końcówki pionowej.", ""),
        ("E60", "czarne", "remis", 50, 36, "Wieczny szach hetmanem przy otwartym królu białych.", ""),
        ("A20", "czarne", "porazka", 33, 38, "Brak kontroli nad centrum w partii angielskiej.", ""),
        ("B10", "czarne", "remis", 48, 39, "Solidny remis czarnymi bez większego ryzyka.", ""),
        ("C50", "biale", "wygrana", 29, 41, "Ładna kombinacja z poświęceniem gońca na f7.", ""),
        ("B20", "czarne", "porazka", 37, 42, "Zbyt wczesne otwarcie centrum przy nieukończonym rozwoju.", ""),
        ("C00", "czarne", "wygrana", 39, 44, "Kontra na skrzydle hetmańskim przyniosła decydującą przewagę.", ""),
        ("D30", "czarne", "porazka", 41, 45, "Trudna obrona w gambicie hetmańskim.", ""),
        ("C60", "biale", "wygrana", 31, 47, "Pewna wygrana białymi w partii hiszpańskiej.", ""),
        ("B20", "czarne", "wygrana", 35, 48, "Szybki kontratak po błędzie przeciwnika w debiucie.", ""),
        ("B10", "biale", "wygrana", 38, 50, "Skuteczny atak na skrzydle królewskim przeciwko Caro-Kann.", ""),
        ("D06", "biale", "wygrana", 42, 52, "Czysta gra pozycyjna od pierwszego ruchu.", ""),
    ]

    mapa_otwarc = {o.kod_eco: o.id for o in Otwarcie.query.all()}
    domyslne_otwarcie = Otwarcie.query.first()
    dzis = date(2026, 12, 14)

    nowe_partie = []
    for kod_eco, kolor, wynik, ruchy, dni_temu, notatka, pgn in szablony_partii:
        otwarcie_id = mapa_otwarc.get(kod_eco, domyslne_otwarcie.id)
        nowe_partie.append(
            Partia(
                data_partii=dzis - timedelta(days=dni_temu),
                kolor=kolor,
                wynik=wynik,
                liczba_ruchow=ruchy,
                notatka=notatka,
                przebieg_pgn=pgn or None,
                user_id=gracz_id,
                otwarcie_id=otwarcie_id,
            )
        )

    db.session.add_all(nowe_partie)
    db.session.commit()


def inicjalizuj_dane_startowe():
    uzupelnij_katalog_eco()

    admin = Uzytkownik.query.filter_by(login="admin").first()
    if not admin:
        admin = Uzytkownik(login="admin", email="admin@chesslog.pl", rola="admin", nick_chesscom="MagnusCarlsen")
        admin.ustaw_haslo("Admin123!")
        db.session.add(admin)

    gracz = Uzytkownik.query.filter_by(login="gracz").first()
    if not gracz:
        gracz = Uzytkownik(login="gracz", email="gracz@chesslog.pl", rola="gracz", nick_chesscom="Hikaru")
        gracz.ustaw_haslo("Gracz123!")
        db.session.add(gracz)

    db.session.commit()

    if Partia.query.filter_by(user_id=gracz.id).count() < 10:
        generuj_partie_demonstracyjne(gracz.id)
        return True

    return False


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