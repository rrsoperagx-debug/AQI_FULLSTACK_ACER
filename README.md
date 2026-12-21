# AQI_FULLSTACK_ACER

Monorepo projektu magisterskiego: frontend Angular dla telemetrii AQI oraz backend Python/FastAPI `magister-aqi-agent`.

## Struktura

- `Aqi-main_front/` — Angular 21, SSR, dashboard i klient HTTP.
- `magister-aqi-agent/` — Python 3.12, FastAPI, deterministyczny pipeline AQI, Kafka/TimescaleDB i testy.

Lokalny podgląd detekcji łączy dashboard z `POST /api/v1/detections/preview`. Jest to wyłącznie symulacja: nie zapisuje danych do Kafki, WORM ani TimescaleDB. Brak PM10 pozostaje `null`, mniej niż dwóch sąsiadów daje `UNKNOWN`, a anomalia nie jest automatycznie oznaczana jako `ATTACK`.

## Wymagania

- Node.js 20.19+ i npm — wymagane przez Angular CLI/SSR.
- Bun 1.4+ — instalacja zależności frontendu oraz testy rdzenia `node:test`.
- Python 3.12 zarządzany przez `uv` — backend.
- Docker Compose jest potrzebny do usług Kafka/TimescaleDB, lecz nie do lokalnego podglądu API.

Katalogi `secrets/`, pliki środowiskowe, klucze, SQLite i dziennik WORM nie są kopiowane. Uzupełnij je lokalnie poza Git przed uruchomieniem pełnego stosu `docker compose`; nie commituj wartości sekretów.

## Uruchomienie lokalnego przepływu UI → API

W terminalu 1, katalog główny monorepo:

```bash
uv sync --project magister-aqi-agent
uv run --project magister-aqi-agent uvicorn --app-dir magister-aqi-agent api:app --host 127.0.0.1 --port 8001
```

W terminalu 2, katalog główny monorepo:

```bash
bun install --cwd Aqi-main_front
bun run --cwd Aqi-main_front dev
```

Dashboard będzie dostępny na `http://localhost:3000`. Akcje **„Sprawdź w backendzie (symulacja)”** i **„Pobierz rzeczywisty PM10 z GIOŚ”** wysyłają żądania do API działającego na `127.0.0.1:8001`. Dla innych hostów ustaw backendową zmienną `AQI_CORS_ORIGINS` na listę dozwolonych originów.

## Testy i kontrola jakości

Backend:

```bash
cd magister-aqi-agent
uv sync
uv run pytest -q
```

Frontend (Node.js musi znajdować się w `PATH`):

```bash
npm test --prefix Aqi-main_front -- --watch=false
bun run --cwd Aqi-main_front test:core
bun run --cwd Aqi-main_front lint
npm run build --prefix Aqi-main_front
```

Angular/Vitest uruchamia pliki `*.spec.ts`; testy rdzenia używające `node:test` są uruchamiane przez `test:core` i Bun.

## Bezpieczeństwo i niezmienniki

- Nie commituj `.env`, katalogów `secrets/`, kluczy, certyfikatów, baz SQLite ani `audit-worm.jsonl`.
- Kafka jest transportem i buforem zdarzeń, nie magazynem WORM.
- LLM może opisywać incydenty, ale klasyfikacja jest deterministyczna; decyzja o incydencie pozostaje po stronie operatora, jeśli dotyczy jej przepływ HitL.
- Szczegóły backendu i etapów pracy znajdują się w `magister-aqi-agent/README.md`, `magister-aqi-agent/STATUS_FAZA0.md` oraz `magister-aqi-agent/STATUS_FAZA1.md`.
