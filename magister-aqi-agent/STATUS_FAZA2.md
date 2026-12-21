# Status Fazy 2 — rzeczywisty odczyt PM10 z GIOŚ

Data: 21 grudnia 2026
Zakres aktywnego modułu: wyłącznie odczytowy endpoint najnowszego pomiaru PM10.
Stan: **zakończony — testy i E2E live zaliczone**.

## Zakres modułu

- FastAPI w `api.py`: `GET /api/v1/measurements/latest`.
- Źródło: oficjalne API GIOŚ, stacja Słupsk `PmSlupKniazi` (`725`),
  stanowisko PM10 `16071`.
- Parametr: PM10, jednostka µg/m³, okres uśredniania 1 h.
- Sąsiedzi z tego samego slotu czasowego: Gdynia `PmGdyPorebsk`,
  Sopot `PmSopBiPlowc`, Gdańsk `PmGdaWyzwole`.
- Odpowiedź zawiera czas pomiaru UTC, czas pobrania UTC, wartość PM10,
  status i medianę sąsiadów, klasyfikację deterministyczną,
  `is_simulation: false` oraz `read_only: true`.
- Endpoint nie publikuje do Kafki i nie zapisuje do WORM ani TimescaleDB.
- Błąd pobrania danych z GIOŚ jest raportowany jako HTTP 502.

## Niezmienniki

- Najnowszy slot jest zachowany także wtedy, gdy `pm10_ug_m3` wynosi `null`.
- Brak pomiaru daje `MISSING_MEASUREMENT`; zero nie zastępuje braku danych.
- Mniej niż dwóch sąsiadów daje `neighbour_status: UNKNOWN`.
- Co najmniej dwóch sąsiadów daje tylko `STATISTICAL_CHECK_REQUIRED`.
- Anomalia nie jest klasyfikowana automatycznie jako `ATTACK`.
- Dane rzeczywiste są jawnie odróżnione od symulacji Fazy 1.

## Dowody walidacji

- Testy API: `uv run pytest -q test_api.py` — **9 passed**.
- Pełny backend: `uv run pytest -q` — **64 passed**.
- E2E live na loopback porcie 8002:
  - `GET /api/v1/health` — HTTP 200.
  - `GET /api/v1/measurements/latest` — HTTP 200.
  - Slot GIOŚ `2026-12-21T09:00:00+00:00`, PM10 `null`,
    trzech sąsiadów, mediana 22,7 µg/m³,
    klasyfikacja `MISSING_MEASUREMENT`.
- Port 8001 zajmował starszy proces API bez endpointu Fazy 2;
  nie został zmodyfikowany.

## Następny krok

Podłączyć dashboard Angulara do endpointu rzeczywistego odczytu albo
rozszerzyć backend o wszystkie stacje PM10 GIOŚ z miast projektu.
