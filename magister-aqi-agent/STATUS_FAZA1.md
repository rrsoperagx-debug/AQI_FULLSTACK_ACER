# Status Fazy 1 — integracja API Angular ↔ magister-aqi-agent

Data: 20 grudnia 2026
Zakres aktywnego modułu: pierwszy, symulacyjny przepływ HTTP detekcji.
Stan: **zakończony — testy, SSR, E2E i lokalne commity zaliczone; bez push**.

## Zakres modułu

- FastAPI w `api.py`: `GET /api/v1/health` i
  `POST /api/v1/detections/preview`.
- Kontrakt wejścia jest ścisły (`extra=forbid`), a zdarzenie wejściowe
  sprawdzane przez istniejący `validate_event` i `schemas/v1`.
- Endpoint preview akceptuje wyłącznie `is_simulation: true`, nie publikuje
  do Kafki, nie zapisuje do WORM/TimescaleDB i nie zastępuje przepływu
  produkcyjnego konsumenta oraz HitL.
- Angular używa jednego klienta HTTP `src/services/api.ts` i konfiguracji
  `src/environments/`; development wskazuje port 8001, production zakłada
  reverse proxy dla `/api/v1`.
- Dashboard pokazuje loading, błąd lub wynik preview. Nie wysyła kluczy ani
  sekretów z przeglądarki.

## Niezmienniki

- `pm10_ug_m3: null` jest zachowane i daje `MISSING_MEASUREMENT`; zero nie jest
  używane jako wartość zastępcza.
- `neighbour_count < 2` daje `neighbour_status: UNKNOWN` i klasyfikację `UNKNOWN`.
- Co najmniej dwóch sąsiadów daje tylko `STATISTICAL_CHECK_REQUIRED`.
  Anomalia nie jest klasyfikowana automatycznie jako `ATTACK`.
- Wszystkie żądania preview są jawnie symulowane i nietrwałe.
- Endpoint health raportuje wyłącznie dostępność procesu API.

## Dowody walidacji

- Backend: `uv run pytest -q` — **61 passed** (w tym preflight originu
  `http://127.0.0.1:3000`).
- E2E API na loopback: `GET /api/v1/health` → HTTP 200; POST z
  `pm10_ug_m3: null` → HTTP 200, `MISSING_MEASUREMENT`, `UNKNOWN`,
  `is_simulation: true`, `preview_only: true`.
- CORS preflight z `http://127.0.0.1:3000` → HTTP 200 i
  `access-control-allow-origin: http://127.0.0.1:3000`.
- Node.js `v24.12.0` był już zainstalowany lokalnie w
  `/home/rrs/.local/opt/node-v24.12.0`; użyto go przez `PATH`, bez `sudo`.
- Angular production SSR: `npm run build` zakończony sukcesem,
  `Prerendered 1 static route`. Pozostało ostrzeżenie istniejącego budżetu
  initial bundle: 1,73 MB przy 1,50 MB oraz ostrzeżenia CommonJS.
- Angular/Vitest: `npm test -- --watch=false` — **1 plik, 1 test passed**.
- Testy rdzenia oparte o `node:test`: `bun run test:core` — **35 passed**.
  Angular builder został ograniczony do `*.spec.ts`; pliki `*.test.ts` są
  jawnie uruchamiane przez kompatybilny runner Bun, a żaden zestaw nie jest
  pominięty.
- Angular lint: `bun run lint` — wszystkie pliki przechodzą.
- Kliknięcie przycisku w przeglądarce pod `http://127.0.0.1:3000` zakończyło się
  wynikiem UI: `UNKNOWN · sąsiedzi: 1 (UNKNOWN) · PM10: 17.8 µg/m³ · symulacja ·
  bez zapisu do Kafka/WORM`. Backend zalogował `OPTIONS` i `POST` z HTTP 200.
  Pierwszy preflight wykrył różnicę originu `127.0.0.1` vs `localhost`;
  dopuszczono jawnie oba warianty i test preflight dodano do pytest.
- API na loopback porcie 8001; port 8000 był zajęty przez niezweryfikowaną
  usługę i nie był modyfikowany.

## Decyzja DoD i dalszy krok

Techniczne bramki testów, buildu i E2E są przechodzące. Uzgodniono dwa osobne
repozytoria: backend `magister-aqi-agent` oraz frontend `Aqi-main_front`.
Frontend śledzi upstream `rrsaiwelt-a11y/Aqi` na gałęzi `main`; backend pozostaje
w swoim repozytorium `aqi-trust`. Utworzono lokalne commity w obu repozytoriach.
Nie wykonano `git push`.

## Uruchomione lokalne commity

- Backend: `feat: expose simulation-only AQI preview API`.
- Frontend: `feat: connect dashboard to AQI backend`.
- Sekrety i lokalne pliki SQLite/WORM nie zostały dodane do indeksu Git.

Uruchomienie usług lokalnie:

    # terminal backendu, katalog magister-aqi-agent
    uv run uvicorn api:app --host 127.0.0.1 --port 8001

    # terminal frontendu, katalog Aqi-main_front
    bun run dev

Frontend developerski wymaga Node.js `20.19+` dostępnego w `PATH`.