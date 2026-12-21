# Status Fazy 3 — wszystkie stacje PM10 GIOŚ miast projektu

Data: 21 grudnia 2026
Zakres aktywnego modułu: rejestr stacji PM10 i rzeczywisty odczyt zbiorczy.
Stan: **zakończony — testy i E2E live zaliczone**.

## Zakres modułu

- Rejestr `PROJECT_PM10_STATIONS` w `gios_adapter.py` obejmuje 8 stacji:
  pięć w Gdańsku oraz po jednej w Gdyni, Sopocie i Słupsku.
- Każda stacja ma zweryfikowany godzinowy sensor PM10 `PM10-1g`.
- Duplikaty sensorów zwracające HTTP 400 dla odczytu godzinowego
  nie są używane jako sensory podstawowe.
- FastAPI udostępnia:
  - `GET /api/v1/stations` — rejestr stacji i luki pokrycia,
  - `GET /api/v1/measurements/latest/all` — najnowszy rzeczywisty slot
    PM10 każdej stacji z korelacją sąsiadów z tego samego slotu.
- Parametr: PM10, jednostka µg/m³, okres uśredniania 1 h.
- Endpoint zbiorczy nie publikuje do Kafki i nie zapisuje do WORM
  ani TimescaleDB.
- Błąd jednej stacji jest raportowany jako `data_status: ERROR`
  bez ukrywania wyników pozostałych stacji.

## Luki pokrycia

- Ustka: brak stacji GIOŚ w rejestrze miast projektu.
- Gdańsk, ul. Powstańców Wielkopolskich (`PmGdaPowWiel`, 706):
  stacja GIOŚ bez stanowiska PM10.

## Niezmienniki

- Brak pomiaru pozostaje `pm10_ug_m3: null` i daje
  `MISSING_MEASUREMENT`.
- Mniej niż dwóch sąsiadów z tego samego slotu daje
  `neighbour_status: UNKNOWN`.
- Co najmniej dwóch sąsiadów daje tylko
  `STATISTICAL_CHECK_REQUIRED`.
- Anomalia nie jest klasyfikowana automatycznie jako `ATTACK`.
- Dane rzeczywiste są jawnie oznaczone `is_simulation: false`
  i `read_only: true`.

## Dowody walidacji

- Testy API: `uv run pytest -q test_api.py` — **12 passed**.
- Pełny backend: `uv run pytest -q` — **67 passed**.
- E2E live na loopback porcie 8001:
  - `GET /api/v1/stations` — HTTP 200, 8 stacji i 2 luki pokrycia.
  - `GET /api/v1/measurements/latest/all` — HTTP 200.
  - Slot `2026-12-21T09:00:00+00:00`: 7 pomiarów dostępnych,
    Słupsk `MISSING`, korelacja sąsiadów `OK`.

## Następny krok

Wyświetlić zbiorczy odczyt stacji w dashboardzie albo przygotować
ewaluację z niezależnym ground truth.
