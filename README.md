# ChessLog — Dziennik Partii Szachowych i Analityka Otwarć

Aplikacja webowa stworzona w języku Python (framework **Flask**) umożliwiająca rejestrowanie partii szachowych, katalogowanie otwarć według klasyfikacji ECO, analizę skuteczności gracza na interaktywnych wykresach oraz pobieranie aktualnych rankingów z publicznego API **Chess.com**.

Projekt zrealizowany zgodnie ze wzorcem architektonicznym **MVC + Service Layer**, wyposażony w pełne **REST API v1** (z walidacją **Marshmallow**) oraz zestaw **12 testów automatycznych (`pytest`)**.

---

## Główne funkcjonalności

* **Uwierzytelnianie i autoryzacja (RBAC):**
  * Rejestracja i logowanie oparte na `Flask-Login` z bezpiecznym haszowaniem haseł (`Werkzeug`).
  * Podział na dwie role: **`gracz`** (pełny CRUD własnych partii, pulpit analityczny, integracja z Chess.com) oraz **`admin`** (dodatkowo zarządzanie globalnym katalogiem otwarć szachowych ECO).
  * Pełna izolacja danych użytkowników (ochrona przed IDOR — brak możliwości podglądu lub edycji cudzych partii).
* **Pulpit analityczny i wizualizacja danych:**
  * Automatyczne obliczanie wskaźników KPI: ogólny *winrate*, skuteczność białymi i czarnymi bierkami oraz średnia liczba ruchów.
  * Interaktywny wykres skuteczności według otwarć ECO wyrenderowany za pomocą **Chart.js**.
* **Integracja z zewnętrznym API (Chess.com Published-Data API):**
  * Pobieranie na żywo aktualnych rankingów **Rapid**, **Blitz** i **Bullet** dla podanego nicku gracza z obsługą błędów sieciowych i timeoutów.
* **REST API v1 (`/api/v1`):**
  * Pełny CRUD dla zasobu partii (`/api/v1/partie`) oraz zarządzanie otwarciami (`/api/v1/otwarcia`) i statystykami (`/api/v1/statystyki`).
  * Filtrowanie po wyniku, kolorze i otwarciu oraz paginacja wyników.
  * Walidacja danych wejściowych i serializacja JSON za pomocą schematów **Marshmallow**.
  * Spójna obsługa błędów HTTP w formacie JSON (`400`, `401`, `403`, `404`, `500`).

---

## Stos technologiczny

* **Backend:** Python 3.12, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF, Marshmallow
* **Baza danych:** SQLite (środowisko lokalne i testy w pamięci RAM), PostgreSQL (środowisko produkcyjne Render)
* **Frontend:** Jinja2, Bootstrap 5, Chart.js
* **Testy:** `pytest`, `unittest.mock` (mockowanie zapytań HTTP)
* **Wdrożenie:** Gunicorn, Render (`render.yaml`, `Procfile`)

---

## Struktura projektu

```text
chesslog-tads/
├── app/
│   ├── __init__.py       # Fabryka aplikacji (Application Factory) i rejestracja blueprintów
│   ├── config.py         # Konfiguracja środowiskowa (SQLite / PostgreSQL)
│   ├── extensions.py     # Inicjalizacja rozszerzeń (db, migrate, login_manager, csrf)
│   ├── models.py         # Modele ORM: Uzytkownik, Otwarcie, Partia
│   ├── forms.py          # Formularze WTForms z walidacją serwerową
│   ├── schemas.py        # Schematy walidacji i serializacji Marshmallow dla REST API
│   ├── services.py       # Logika biznesowa (statystyki KPI, integracja z Chess.com API)
│   ├── auth.py           # Blueprint uwierzytelniania (/konto) i dekorator ról
│   ├── panel.py          # Blueprint widoków HTML użytkownika i administratora
│   ├── api.py            # Blueprint REST API (/api/v1)
│   ├── errors.py         # Obsługa błędów HTTP (HTML oraz JSON dla /api/*)
│   └── templates/        # Szablony HTML (Bootstrap 5 + Chart.js)
├── migrations/           # Migracje schematu bazy danych (Alembic / Flask-Migrate)
├── tests/
│   ├── conftest.py       # Fikstury pytest i izolowana baza SQLite w pamięci RAM
│   ├── test_api_i_auth.py# Testy modeli, logowania, ról, izolacji danych i CRUD API
│   └── test_services.py  # Testy obliczeń statystyk oraz mocki zapytań do Chess.com
├── Procfile              # Konfiguracja procesu web dla serwera Gunicorn
├── render.yaml           # Definicja infrastruktury w chmurze Render (Web Service + PostgreSQL)
├── requirements.txt      # Zależności projektu
└── run.py                # Punkt wejścia aplikacji i inicjalizacja danych startowych