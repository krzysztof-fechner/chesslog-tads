# ChessLog — Dziennik Partii Szachowych i Analityka Otwarć

Aplikacja webowa stworzona w języku Python (framework **Flask**) umożliwiająca rejestrowanie partii szachowych wraz z pełnym zapisem posunięć (PGN), korzystanie z pełnego katalogu otwarć według klasyfikacji ECO (tomy A–E), analizę skuteczności gracza na interaktywnych wykresach oraz analizę na żywo dowolnego profilu z publicznego API **Chess.com**.

Projekt zrealizowany zgodnie ze wzorcem architektonicznym **MVC + Service Layer**, wyposażony w pełne **REST API v1** (z walidacją **Marshmallow**) oraz zestaw **12 testów automatycznych (`pytest`)**.

---

## Główne funkcjonalności

- **Uwierzytelnianie i autoryzacja (RBAC):**
  - Rejestracja i logowanie oparte na `Flask-Login` z bezpiecznym haszowaniem haseł (`Werkzeug`).
  - Podział na dwie role: **`gracz`** (pełny CRUD własnych partii, pulpit analityczny, analiza profilu Chess.com) oraz **`admin`** (dodatkowo zarządzanie globalnym katalogiem otwarć szachowych ECO).
  - Pełna izolacja danych użytkowników (ochrona przed IDOR — brak możliwości podglądu lub edycji cudzych partii).
- **Interaktywna szachownica i zapis przebiegu partii (PGN):**
  - Wprowadzanie przebiegu partii poprzez przeciąganie bierek na interaktywnej szachownicy (**`chess.js`** + **`chessboard.js`**) z pełną walidacją legalności ruchów, automatycznym obracaniem planszy dla białych/czarnych oraz automatycznym zliczaniem liczby pełnych ruchów.
  - Możliwość wczytania gotowego zapisu PGN z zewnątrz oraz odtwarzania zapisanych partii krok po kroku (`|< Start`, `< Poprzedni`, `Następny >`, `Koniec >|`) w oknie modalnym na liście partii.
- **Pełny katalog oficjalnych otwarć ECO (A00–E97):**
  - Dedykowany moduł słownikowy `app/eco_dane.py` z polskimi nazwami i opisami strategicznymi ze wszystkich pięciu tomów klasyfikacji ECO, automatycznie synchronizowany z bazą danych przy starcie aplikacji.
- **Pulpit analityczny i wizualizacja danych:**
  - Automatyczne obliczanie wskaźników KPI: ogólny *winrate*, skuteczność białymi i czarnymi bierkami oraz średnia liczba ruchów.
  - Poziome wykresy słupkowe **TOP 8 najczęstszych otwarć** (z podziałem na wygrane, remisy i porażki) wyrenderowane za pomocą **Chart.js**.
- **Analizator profilu Chess.com na żywo (Chess.com Published-Data API):**
  - Pobieranie aktualnych rankingów **Rapid**, **Blitz** i **Bullet** oraz analiza w locie ostatnich **50, 150 lub 300 partii** dla dowolnego gracza (bez zaśmiecania prywatnego dziennika użytkownika).
- **REST API v1 (`/api/v1`):**
  - Pełny CRUD dla zasobu partii (`/api/v1/partie`) oraz zarządzanie otwarciami (`/api/v1/otwarcia`) i statystykami (`/api/v1/statystyki`).
  - Filtrowanie po wyniku, kolorze i otwarciu oraz paginacja wyników.
  - Walidacja danych wejściowych i serializacja JSON za pomocą schematów **Marshmallow**.
  - Spójna obsługa błędów HTTP w formacie JSON (`400`, `401`, `403`, `404`, `500`).

---

## Stos technologiczny

- **Backend:** Python 3.12, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF, Marshmallow
- **Baza danych:** SQLite (środowisko lokalne i testy w pamięci RAM), PostgreSQL (środowisko produkcyjne Render)
- **Frontend:** Jinja2, Bootstrap 5, Chart.js, `chess.js`, `chessboard.js`
- **Testy:** `pytest`, `unittest.mock` (mockowanie zapytań HTTP)
- **Wdrożenie:** Gunicorn, Render (`render.yaml`, `Procfile`)

---

## Struktura projektu

```text
chesslog-tads/
├── app/
│   ├── __init__.py       # Fabryka aplikacji (Application Factory) i rejestracja blueprintów
│   ├── config.py         # Konfiguracja środowiskowa (SQLite / PostgreSQL)
│   ├── eco_dane.py       # Katalog oficjalnych otwarć szachowych ECO (tomy A–E)
│   ├── extensions.py     # Inicjalizacja rozszerzeń (db, migrate, login_manager, csrf)
│   ├── models.py         # Modele ORM: Uzytkownik, Otwarcie, Partia (wraz z polem przebieg_pgn)
│   ├── forms.py          # Formularze WTForms z walidacją serwerową
│   ├── schemas.py        # Schematy walidacji i serializacji Marshmallow dla REST API
│   ├── services.py       # Logika biznesowa (statystyki KPI, analiza na żywo z Chess.com API)
│   ├── auth.py           # Blueprint uwierzytelniania (/konto) i dekorator ról
│   ├── panel.py          # Blueprint widoków HTML użytkownika i administratora
│   ├── api.py            # Blueprint REST API (/api/v1)
│   ├── errors.py         # Obsługa błędów HTTP (HTML oraz JSON dla /api/*)
│   └── templates/        # Szablony HTML (Bootstrap 5 + Chart.js + chessboard.js)
├── migrations/           # Migracje schematu bazy danych (Alembic / Flask-Migrate)
├── tests/
│   ├── conftest.py       # Fikstury pytest i izol