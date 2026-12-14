import requests


def oblicz_statystyki_gracza(partie):
    liczba_partii = len(partie)
    if liczba_partii == 0:
        return {
            "liczba_partii": 0,
            "wygrane": 0,
            "remisy": 0,
            "porazki": 0,
            "winrate": 0.0,
            "winrate_biale": 0.0,
            "winrate_czarne": 0.0,
            "srednia_ruchow": 0.0,
            "wykres_etykiety": [],
            "wykres_wartosci": [],
        }

    wygrane = sum(1 for p in partie if p.wynik == "wygrana")
    remisy = sum(1 for p in partie if p.wynik == "remis")
    porazki = sum(1 for p in partie if p.wynik == "porazka")
    winrate = round((wygrane / liczba_partii) * 100, 1)

    biale = [p for p in partie if p.kolor == "biale"]
    czarne = [p for p in partie if p.kolor == "czarne"]

    winrate_biale = round((sum(1 for p in biale if p.wynik == "wygrana") / len(biale)) * 100, 1) if biale else 0.0
    winrate_czarne = round((sum(1 for p in czarne if p.wynik == "wygrana") / len(czarne)) * 100, 1) if czarne else 0.0
    srednia_ruchow = round(sum(p.liczba_ruchow for p in partie) / liczba_partii, 1)

    statystyki_otwarc = {}
    for p in partie:
        etykieta = f"{p.otwarcie.kod_eco} {p.otwarcie.nazwa}"
        if etykieta not in statystyki_otwarc:
            statystyki_otwarc[etykieta] = {"wszystkie": 0, "wygrane": 0}
        statystyki_otwarc[etykieta]["wszystkie"] += 1
        if p.wynik == "wygrana":
            statystyki_otwarc[etykieta]["wygrane"] += 1

    wykres_etykiety = list(statystyki_otwarc.keys())
    wykres_wartosci = [
        round((dane["wygrane"] / dane["wszystkie"]) * 100, 1)
        for dane in statystyki_otwarc.values()
    ]

    return {
        "liczba_partii": liczba_partii,
        "wygrane": wygrane,
        "remisy": remisy,
        "porazki": porazki,
        "winrate": winrate,
        "winrate_biale": winrate_biale,
        "winrate_czarne": winrate_czarne,
        "srednia_ruchow": srednia_ruchow,
        "wykres_etykiety": wykres_etykiety,
        "wykres_wartosci": wykres_wartosci,
    }


def pobierz_ranking_chesscom(nick):
    if not nick:
        return {"status": "brak_nicku"}

    url = f"https://api.chess.com/pub/player/{nick.strip().lower()}/stats"
    naglowki = {"User-Agent": "ChessLog-TADS-StudentProject/1.0"}

    try:
        odpowiedz = requests.get(url, headers=naglowki, timeout=5)
        if odpowiedz.status_code == 404:
            return {"status": "nie_znaleziono", "nick": nick}
        odpowiedz.raise_for_status()
        dane = odpowiedz.json()
    except requests.RequestException:
        return {"status": "blad_polaczenia", "nick": nick}

    return {
        "status": "ok",
        "nick": nick,
        "rapid": dane.get("chess_rapid", {}).get("last", {}).get("rating"),
        "blitz": dane.get("chess_blitz", {}).get("last", {}).get("rating"),
        "bullet": dane.get("chess_bullet", {}).get("last", {}).get("rating"),
    }