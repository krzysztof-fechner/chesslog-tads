from datetime import datetime
import re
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
            "wykres_szczegoly": [],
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
        klucz = f"{p.otwarcie.kod_eco} {p.otwarcie.nazwa}"
        if klucz not in statystyki_otwarc:
            statystyki_otwarc[klucz] = {"wszystkie": 0, "wygrane": 0, "remisy": 0, "porazki": 0}
        statystyki_otwarc[klucz]["wszystkie"] += 1
        if p.wynik == "wygrana":
            statystyki_otwarc[klucz]["wygrane"] += 1
        elif p.wynik == "remis":
            statystyki_otwarc[klucz]["remisy"] += 1
        else:
            statystyki_otwarc[klucz]["porazki"] += 1

    top_otwarcia = sorted(
        statystyki_otwarc.items(),
        key=lambda item: (item[1]["wszystkie"], item[1]["wygrane"]),
        reverse=True,
    )[:8]

    wykres_etykiety = [f"{nazwa} ({dane['wszystkie']})" for nazwa, dane in top_otwarcia]
    wykres_wartosci = [
        round((dane["wygrane"] / dane["wszystkie"]) * 100, 1)
        for _, dane in top_otwarcia
    ]
    wykres_szczegoly = [
        f"W: {dane['wygrane']} | R: {dane['remisy']} | P: {dane['porazki']}"
        for _, dane in top_otwarcia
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
        "wykres_szczegoly": wykres_szczegoly,
    }


def pobierz_ranking_chesscom(nick):
    if not nick or not nick.strip():
        return {"status": "nie_znaleziono", "nick": nick}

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


def _parsuj_wynik_chesscom(kod_wyniku):
    if kod_wyniku == "win":
        return "wygrana"
    if kod_wyniku in ("agreed", "stalemate", "repetition", "insufficient", "50move", "timevsinsufficient"):
        return "remis"
    return "porazka"


def _wyciagnij_tag_pgn(pgn, nazwa_tagu, domyslna=""):
    dopasowanie = re.search(rf'\[{nazwa_tagu}\s+"([^"]+)"\]', pgn)
    return dopasowanie.group(1) if dopasowanie else domyslna


def analizuj_partie_chesscom(nick, limit=50):
    if not nick or not nick.strip():
        return {"status": "brak_nicku"}

    czysty_nick = nick.strip().lower()
    naglowki = {"User-Agent": "ChessLog-TADS-StudentProject/1.0"}
    liczba_miesiecy = 1 if limit <= 50 else (3 if limit <= 150 else 6)

    try:
        resp_arch = requests.get(
            f"https://api.chess.com/pub/player/{czysty_nick}/games/archives",
            headers=naglowki,
            timeout=6,
        )
        if resp_arch.status_code == 404:
            return {"status": "nie_znaleziono"}
        resp_arch.raise_for_status()
        archiwa = resp_arch.json().get("archives", [])
        if not archiwa:
            return {"status": "brak_partii"}

        surowe_gry = []
        for url_miesiaca in archiwa[-liczba_miesiecy:]:
            resp_gry = requests.get(url_miesiaca, headers=naglowki, timeout=8)
            resp_gry.raise_for_status()
            surowe_gry.extend(resp_gry.json().get("games", []))
    except requests.RequestException:
        return {"status": "blad_polaczenia"}

    przeanalizowane = []
    for gra in reversed(surowe_gry):
        if gra.get("rules") != "chess":
            continue

        biale = gra.get("white", {})
        czarne = gra.get("black", {})

        if biale.get("username", "").lower() == czysty_nick:
            kolor = "biale"
            wynik = _parsuj_wynik_chesscom(biale.get("result", ""))
        elif czarne.get("username", "").lower() == czysty_nick:
            kolor = "czarne"
            wynik = _parsuj_wynik_chesscom(czarne.get("result", ""))
        else:
            continue

        pgn = gra.get("pgn", "")
        kod_eco = _wyciagnij_tag_pgn(pgn, "ECO", "A00")[:10].upper()
        eco_url = gra.get("eco") or _wyciagnij_tag_pgn(pgn, "ECOUrl", "")
        if eco_url and "/openings/" in eco_url:
            surowa_nazwa = eco_url.split("/openings/")[-1].split("?")[0]
            czesc_glowna = re.split(r"-\d+\.", surowa_nazwa)[0]
            nazwa_otwarcia = czesc_glowna.replace("-", " ").strip()[:55] or f"Otwarcie {kod_eco}"
        else:
            nazwa_otwarcia = f"Otwarcie {kod_eco}"

        przeanalizowane.append(
            {
                "kolor": kolor,
                "wynik": wynik,
                "otwarcie": f"{kod_eco} {nazwa_otwarcia}",
            }
        )

        if len(przeanalizowane) >= limit:
            break

    suma = len(przeanalizowane)
    if suma == 0:
        return {"status": "brak_partii"}

    wygrane = sum(1 for g in przeanalizowane if g["wynik"] == "wygrana")
    remisy = sum(1 for g in przeanalizowane if g["wynik"] == "remis")
    porazki = sum(1 for g in przeanalizowane if g["wynik"] == "porazka")

    biale_gry = [g for g in przeanalizowane if g["kolor"] == "biale"]
    czarne_gry = [g for g in przeanalizowane if g["kolor"] == "czarne"]

    statystyki_otwarc = {}
    for g in przeanalizowane:
        klucz = g["otwarcie"]
        if klucz not in statystyki_otwarc:
            statystyki_otwarc[klucz] = {"wszystkie": 0, "wygrane": 0, "remisy": 0, "porazki": 0}
        statystyki_otwarc[klucz]["wszystkie"] += 1
        if g["wynik"] == "wygrana":
            statystyki_otwarc[klucz]["wygrane"] += 1
        elif g["wynik"] == "remis":
            statystyki_otwarc[klucz]["remisy"] += 1
        else:
            statystyki_otwarc[klucz]["porazki"] += 1

    top_otwarcia = sorted(
        statystyki_otwarc.items(),
        key=lambda item: (item[1]["wszystkie"], item[1]["wygrane"]),
        reverse=True,
    )[:8]

    return {
        "status": "ok",
        "liczba_partii": suma,
        "wygrane": wygrane,
        "remisy": remisy,
        "porazki": porazki,
        "winrate": round((wygrane / suma) * 100, 1),
        "winrate_biale": round((sum(1 for g in biale_gry if g["wynik"] == "wygrana") / len(biale_gry)) * 100, 1) if biale_gry else 0.0,
        "winrate_czarne": round((sum(1 for g in czarne_gry if g["wynik"] == "wygrana") / len(czarne_gry)) * 100, 1) if czarne_gry else 0.0,
        "wykres_etykiety": [f"{nazwa} ({dane['wszystkie']})" for nazwa, dane in top_otwarcia],
        "wykres_wartosci": [round((dane["wygrane"] / dane["wszystkie"]) * 100, 1) for _, dane in top_otwarcia],
        "wykres_szczegoly": [f"W: {dane['wygrane']} | R: {dane['remisy']} | P: {dane['porazki']}" for _, dane in top_otwarcia],
    }