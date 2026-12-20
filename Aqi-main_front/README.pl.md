<div align="center">

# Pomorskie AQI Zero Trust

### Telemetria środowiskowa, wykrywanie anomalii i projektowanie systemów z myślą o bezpieczeństwie.

Interaktywny workspace Angular do analizy telemetrii jakości powietrza w województwie pomorskim. Łączy dashboard AQI, symulacje Zero Trust, analizę anomalii, koncepcję audytu WORM i dokumentację architektury.

[Demo online](https://pomorskie-aqi-zero-trust.ai.studio/) · [Repozytorium](https://github.com/rrsaiwelt-a11y/Aqi) · [Zgłoś problem](https://github.com/rrsaiwelt-a11y/Aqi/issues) · [English](README.md)

[![Angular](https://img.shields.io/badge/Angular-21-DD0031?logo=angular&logoColor=white)](https://angular.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Testy](https://img.shields.io/badge/testy-Vitest-6E9F18?logo=vitest&logoColor=white)](https://vitest.dev/)
[![Licencja: MIT](https://img.shields.io/badge/Licencja-MIT-green.svg)](LICENSE)

</div>

---

## O projekcie

**Pomorskie AQI Zero Trust** to interaktywna aplikacja demonstracyjna pokazująca, jak obserwować i oceniać telemetrię środowiskową z perspektywy bezpieczeństwa. Łączy widoki operacyjne z materiałami architektonicznymi dla lokalizacji takich jak Ustka, Słupsk i Trójmiasto.

| Widok | Możliwości |
| --- | --- |
| **Dashboard AQI** | Geograficzny (Google Maps + heatmapa) i czasowy (Recharts, D3.js) podgląd telemetrii jakości powietrza. |
| **Korytarz 3D** | Przestrzenna wizualizacja Three.js korytarza Ustka – Słupsk – Trójmiasto. |
| **Asystent AI** | Wieloturowy czat SOC (Gemini) z formatowaniem Markdown, Google Search/Maps Grounding, transkrypcją i zapisem w Firestore. |
| **Symulator Zero Trust** | Interaktywne scenariusze DSR S1–S7, przepływ 6 agentów oraz decyzje operatora HitL. |
| **Detekcja anomalii** | Analiza nietypowych wzorców danych telemetrycznych i podział na kategorie ryzyka. |
| **Audyt WORM** | Eksploracja, filtrowanie i eksport CSV odpornego na manipulacje dziennika audytowego. |
| **Architektura i DDL** | Materiały referencyjne o architekturze, DDL TimescaleDB, podpisach Ed25519 i koncepcji pracy magisterskiej. |

> **Zakres projektu:** Repozytorium zawiera frontend i demonstrator koncepcyjny (`v1.0-concept-demo`). Pojęcia takie jak mTLS, Ed25519 i WORM opisują model systemu prezentowany przez projekt. Sam interfejs nie potwierdza wdrożenia produkcyjnych zabezpieczeń ani dostępu do rzeczywistego strumienia danych AQI.

### Docelowy stos badawczy (z konspektu pracy magisterskiej)

Poza samym demonstratorem UI docelowa architektura badawcza (DSR) łączy adaptery brzegowe i podpisywanie w języku **Rust**, deterministyczny potok walidacji i korelacji przestrzenno-statystycznej w **Python L1/L2** oraz magistralę zdarzeń **Apache Kafka (KRaft) over mTLS** (komponent `mqtt-mtls-status-bar` w interfejsie ilustruje jedynie opcjonalny wariant warstwy brzegowej, nieobecny w głównym konspekcie pracy), z utrwalaniem w **TimescaleDB/PostGIS WORM**. Niezaprzeczalność i zgodność regulacyjną zapewniają kanonizacja JSON zgodna z **RFC 8785**, łańcuch hashów **SHA-256 chain**, rygorystyczna obsługa pomiarów **PM10 + inwariant `null`** (brak pomiaru oznaczany jawnie jako `null`, nigdy `0`, bez interpolacji wspólnego mianownika) oraz mechanizmy zarządzania ryzykiem zgodne z **NIS2 art. 21**.

## Demo i zrzuty ekranu

Wdrożone demo frontendowe jest dostępne pod adresem [https://pomorskie-aqi-zero-trust.ai.studio/](https://pomorskie-aqi-zero-trust.ai.studio/). Aplikację można też uruchomić lokalnie zgodnie z instrukcją poniżej.

<div align="center">

| Podgląd 1 | Podgląd 2 | Podgląd 3 |
| --- | --- | --- |
| ![Podgląd Pomorskie AQI Zero Trust 1](public/assets/aistudio/image_717dc2d6.png) | ![Podgląd Pomorskie AQI Zero Trust 2](public/assets/aistudio/image_9dc195d3.png) | ![Podgląd Pomorskie AQI Zero Trust 3](public/assets/aistudio/image_cb270541.png) |

</div>

## Technologie

- **Angular 21** — standalone components i signals
- **TypeScript 5.9** i **RxJS 7**
- **Angular Material/CDK** i **Tailwind CSS 4**
- **Google Maps** — kontekst geograficzny
- **Express 5** i Angular SSR
- **Vitest** i **jsdom** — testy
- **ESLint** / Angular ESLint — kontrola jakości kodu

## Uruchomienie

### Wymagania

- Node.js zgodny z Angular 21 (zalecany Node.js 20.19+)
- npm lub Bun
- Dane dostępowe API dla używanych integracji (zob. [Konfiguracja środowiska](#konfiguracja-środowiska))

### Instalacja i start

```bash
git clone https://github.com/rrsaiwelt-a11y/Aqi.git
cd Aqi
npm install
npm start
```

Domyślnie serwer deweloperski Angulara będzie dostępny pod adresem `http://localhost:4200`.

### Lokalne połączenie z `magister-aqi-agent`

Dashboard zawiera symulacyjny podgląd detekcji obsługiwany przez API FastAPI.
Uruchom backend w katalogu projektu `magister-aqi-agent`:

```bash
uv sync
uv run uvicorn api:app --host 127.0.0.1 --port 8001
```

Frontend uruchom w konfiguracji deweloperskiej (`bun run dev` lub
`npm run dev`). Angular wskazuje wtedy `http://127.0.0.1:8001`; przeglądarka
nie otrzymuje żadnych kluczy API. Backend domyślnie dopuszcza originy localhost
na portach 3000 i 4200. Inne adresy skonfiguruj po stronie backendu przez
`AQI_CORS_ORIGINS`.

Akcja dashboardu **„Sprawdź w backendzie (symulacja)”** wysyła PM10 wybranej
stacji i liczbę sąsiadów do `POST /api/v1/detections/preview`. Endpoint waliduje
`schemas/v1`, zwraca deterministyczny wstępny wynik, ale nie publikuje do Kafki,
nie zapisuje do WORM i nie klasyfikuje anomalii jako ataku. Brak PM10 pozostaje
`null`, a mniej niż dwóch sąsiadów daje `UNKNOWN`. W konfiguracji produkcyjnej
reverse proxy powinno kierować ścieżkę `/api/v1` do FastAPI.

Aby uruchomić aplikację na porcie `3000` z dostępem przez interfejs sieciowy:

```bash
npm run dev
```

W przypadku Bun:

```bash
bun install
bun run dev
```

## Konfiguracja środowiska

Plik `.env.example` zawiera oczekiwane zmienne. Utwórz lokalny plik środowiskowy i uzupełnij wartości odpowiednie dla swojego wdrożenia:

```bash
cp .env.example .env
```

```dotenv
GEMINI_API_KEY="twoj-klucz-gemini"
APP_URL="http://localhost:4200"
GOOGLE_MAPS_API_KEY="twoj-klucz-google-maps"
```

| Zmienna | Zastosowanie |
| --- | --- |
| `GEMINI_API_KEY` | Klucz używany do wywołań Gemini. Nie publikuj go ani nie commituj. |
| `APP_URL` | Bazowy adres aplikacji wykorzystywany m.in. w odwołaniach do własnych endpointów. |
| `GOOGLE_MAPS_API_KEY` | Włącza funkcje Google Maps. Ogranicz klucz do wymaganych API i originów. |

Niektóre platformy wdrożeniowe wstrzykują wartości przez konfigurację sekretów lub środowiska uruchomieniowego. Korzystaj z zaleceń platformy i nie umieszczaj sekretów w repozytorium ani publicznym bundlu klienta.

## Polecenia deweloperskie

| Polecenie | Opis |
| --- | --- |
| `npm start` | Uruchamia serwer deweloperski Angulara. |
| `npm run dev` | Uruchamia aplikację na porcie `3000`, z hostem `0.0.0.0`. |
| `npm run build` | Tworzy build produkcyjny. |
| `npm run watch` | Buduje aplikację w trybie obserwowania zmian. |
| `npm test` | Uruchamia skonfigurowany zestaw testów. |
| `bun run test:core` | Uruchamia testy TypeScript oparte na `node:test` przez zgodny runner Bun. |
| `npm run lint` | Uruchamia lintowanie Angulara. |
| `npm run serve:ssr:app` | Serwuje wygenerowany bundle SSR (po odpowiednim buildzie). |

## Architektura i struktura kodu

```text
src/
├── app/
│   ├── components/
│   │   ├── d3-historical-trend-chart.ts      # Wykres D3.js trendów historycznych AQI/PM
│   │   ├── d3-threshold-telemetry-chart.ts   # Wykres D3.js porównania progów
│   │   ├── google-map-heatmap-overlay.ts     # Nakładka heatmapy stężeń na mapie
│   │   ├── mqtt-mtls-status-bar.ts           # Opcjonalny wariant brzegowy (symulacja MQTT mTLS)
│   │   └── recharts-last-hour-aqi-panel.ts   # Panel Recharts AQI z ostatniej godziny
│   ├── core/
│   │   ├── ai-persistence-helpers.ts         # Sanityzacja zapisów Firestore i kontekst telemetrii
│   │   ├── ai-persistence-helpers.test.ts    # Testy helperów AI/Firestore
│   │   ├── architecture-blueprints.ts        # Materiały referencyjne architektury i DDL
│   │   ├── firebase-client.ts                # Inicjalizacja Firebase (Auth + Firestore)
│   │   ├── firebase-soc-store.ts             # Magazyn sesji czatu i spraw SOC w Firestore
│   │   ├── google-maps-loader.ts             # Ładowanie Google Maps JS API
│   │   ├── markdown-formatter.ts             # Parser AST Markdown dla czatu wieloturowego
│   │   ├── markdown-formatter.test.ts        # Testy parsera Markdown
│   │   ├── telemetry-store.ts                # Wspólny stan aplikacji i interakcje
│   │   ├── thesis-concept.ts                 # Konspekt pracy, scenariusze DSR S1–S7, IEEE
│   │   ├── zero-trust-engine.ts              # Silnik L1/L2, WORM i metryki DSR
│   │   └── zero-trust-engine.test.ts         # Testy silnika Zero Trust
│   ├── views/
│   │   ├── ai-assistant-view.ts              # Wieloturowy asystent SOC AI (Gemini)
│   │   ├── ai-markdown-message.ts            # Komponent formatowania wiadomości czatu
│   │   ├── anomalies-view.ts                 # Analityka anomalii i kategorie ryzyka
│   │   ├── architecture-view.ts              # Architektura, DDL i koncepcja pracy dyplomowej
│   │   ├── corridor-3d-view.ts               # Wizualizacja 3D korytarza w Three.js
│   │   ├── dashboard-view.ts                 # Główny dashboard AQI dla Pomorza
│   │   ├── simulator-view.ts                 # Symulator Zero Trust S1–S7 i bramka HitL
│   │   └── worm-audit-view.ts                # Eksplorator, filtry i eksport CSV logów WORM
│   ├── app.ts                                # Główny komponent i nawigacja
│   ├── app.html
│   ├── app.css
│   ├── app.config.ts
│   ├── app.config.server.ts
│   ├── app.routes.ts
│   ├── app.routes.server.ts
│   └── app.spec.ts
├── index.html
├── main.ts
├── main.server.ts
├── server.ts                                 # Punkt wejścia Express/SSR i proxy Gemini AI
└── styles.css
public/
└── assets/aistudio/                          # Obrazy podglądowe
firestore.rules                               # Reguły bezpieczeństwa Firestore
firestore.rules.test.ts                       # Testy reguł bezpieczeństwa
firebase-blueprint.json                       # Schemat kolekcji Firestore
security_spec.md                              # Specyfikacja bezpieczeństwa Zero Trust
```

Główny komponent i `TelemetryStore` zarządzają nawigacją między widokami oraz współdzielonym stanem aplikacji, a `FirebaseSocStore` odpowiada za zapis sesji i spraw SOC po zalogowaniu. Widoki i wykresy są importowane jako komponenty standalone Angulara, natomiast `server.ts` obsługuje SSR oraz endpointy proxy `/api/*`.

## Bezpieczeństwo i dane

Projekt prezentuje koncepcje bezpieczeństwa telemetrii, m.in. weryfikację urządzeń i danych, podpisy Ed25519 (w docelowym modelu z kanonizacją RFC 8785), **Apache Kafka (KRaft) over mTLS** (przy czym interfejs zawiera dodatkowo opcjonalną symulację warstwy brzegowej MQTT over mTLS), wykrywanie anomalii oraz niezmienny dziennik audytowy oparty na łańcuchu SHA-256 w stylu WORM. Przed wykorzystaniem z prawdziwymi urządzeniami lub danymi wrażliwymi:

- Traktuj aplikację jako demonstrator, dopóki integracje produkcyjne i zabezpieczenia nie zostaną wdrożone oraz niezależnie zweryfikowane.
- Nie umieszczaj kluczy API ani prywatnych kluczy podpisujących w repozytorium, bundlu przeglądarkowym, logach ani zrzutach ekranu.
- Ogranicz klucze Google Maps do wymaganych API i originów aplikacji.
- Zweryfikuj obsługę po stronie serwera, uwierzytelnianie, autoryzację, bezpieczeństwo transportu, rotację kluczy, retencję i integralność audytu.
- Weryfikuj telemetrię z zaufanymi źródłami — dashboard ani symulacja nie są autorytatywnym pomiarem.

## Współtworzenie

Zapraszamy do współpracy. W przypadku większych zmian najpierw otwórz issue, aby omówić kierunek. Dołącz odpowiednie testy i przed pull requestem uruchom właściwe kontrole:

```bash
npm test
npm run lint
npm run build
```

## Licencja

Projekt jest udostępniony na licencji MIT. Szczegóły znajdują się w pliku [LICENSE](LICENSE).

---

<div align="center">

**Lepszy wgląd w jakość powietrza. Mocniejszy model zaufanej telemetrii.**

</div>
