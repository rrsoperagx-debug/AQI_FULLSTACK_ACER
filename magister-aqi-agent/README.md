# magister-aqi-agent

Lokalny prototyp agenta AQI dla pracy magisterskiej o architekturze Zero Trust
do przetwarzania, weryfikacji i audytu danych jakości powietrza.

## Integracja HTTP z frontendem Angular

`api.py` udostępnia FastAPI z kontraktem:

- `GET /api/v1/health` — stan procesu API (nie deklaruje gotowości Kafki ani bazy),
- `POST /api/v1/detections/preview` — wyłącznie symulacyjny, nietrwały podgląd
    deterministycznego etapu walidacji PM10.
- `GET /api/v1/measurements/latest` — tylko odczyt najnowszego rzeczywistego
    pomiaru PM10 GIOŚ i pomiarów sąsiednich.
- `GET /api/v1/stations` — rejestr zweryfikowanych stacji PM10 GIOŚ
    miast projektu i jawne luki pokrycia.
- `GET /api/v1/measurements/latest/all` — tylko odczyt najnowszych
    rzeczywistych pomiarów PM10 wszystkich stacji projektu.

Podgląd wymaga `is_simulation: true`, waliduje wejście względem
`schemas/v1/ingest-raw.schema.json`, nie publikuje do Kafki, nie zapisuje WORM
i nie podejmuje decyzji ATTACK ani HitL. Mniej niż dwóch sąsiadów daje
`UNKNOWN`; brak PM10 pozostaje `null`.

Uruchomienie lokalne dla bieżącego monorepo (port 8001):

        uv sync
        uv run uvicorn api:app --host 127.0.0.1 --port 8001

CORS domyślnie dopuszcza `localhost` oraz `127.0.0.1` na portach 3000 i 4200.
W środowisku docelowym ustaw `AQI_CORS_ORIGINS` na listę dozwolonych originów
oddzielonych przecinkami. Nie umieszczaj kluczy backendu w konfiguracji Angulara.

Frontend wybiera bazowy URL w plikach `src/environments/`:
development używa `http://127.0.0.1:8001`, a production zakłada reverse proxy
pod tym samym originem, które kieruje `/api/v1` do FastAPI.
Szczegóły uruchomienia i status bramki: `STATUS_FAZA1.md`.

## Zakres Fazy 0

- deterministyczny graf LangGraph do klasyfikacji zdarzeń PM10,
- lokalny model Qwen3.5 9B przez Ollama wyłącznie do opisu incydentu,
- Kafka 4.4.0 w trybie KRaft jako transport zdarzeń,
- topic aqi.ingest.raw.v1,
- producent i konsument w Pythonie przez confluent-kafka,
- testy niezmienników AQI w pytest.

Kafka pełni rolę transportu i bufora zdarzeń. Nie jest magazynem WORM.

## Niezmienniki AQI

- Brak pomiaru PM10 to null, nigdy 0.
- Brak stacji sąsiednich wymusza status UNKNOWN.
- Anomalia statystyczna nie jest automatycznie atakiem.
- Symulacja jest jawnie oznaczona polem is_simulation.
- LLM opisuje incydent, ale nie zmienia klasyfikacji deterministycznej.
- Czas detekcji i czas reakcji Human-in-the-Loop będą mierzone osobno.

## Wymagania

- Python 3.12 zarządzany przez uv,
- Docker z Docker Compose,
- Ollama z modelem qwen3.5:9b do testu LLM.

## Uruchomienie

Instalacja zależności:

    uv sync

Testy:

    uv run pytest -q

Kafka:

    sudo docker compose up -d
    sudo docker compose ps

Topic:

    sudo docker exec magister-kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server 127.0.0.1:9092 --create --if-not-exists --topic aqi.ingest.raw.v1 --partitions 3 --replication-factor 1 --config retention.ms=604800000

Producent i konsument:

    uv run python producer.py
    uv run python consumer.py

Graf z lokalnym LLM:

    uv run python agent.py

## Pliki

- agent.py — graf LangGraph i węzeł opisu incydentu,
- producer.py — producent zdarzeń AQI,
- consumer.py — konsument przekazujący zdarzenia do grafu,
- llm_check.py — szybki test integracji z Ollama,
- test_agent.py — testy niezmienników,
- compose.yaml — lokalna Kafka KRaft.
- api.py — FastAPI, health check i symulacyjny preview detekcji.
- test_api.py — testy kontraktu HTTP i niezmienników AQI.

## Bezpieczeństwo

Pliki .env, klucze prywatne i certyfikaty nie trafiają do Git.
Publikowanie repozytorium wymaga osobnej decyzji właściciela.

## Checkpoint i Human-in-the-Loop

Graf hitl_graph używa checkpointera MemorySaver i wymaga thread_id.
Po klasyfikacji incydentu graf zatrzymuje się w węźle hitl_review
i czeka na decyzję operatora: APPROVE, REJECT albo ESCALATE.
LLM opisuje incydent, ale decyzję podejmuje człowiek.

Demo:

    uv run python hitl_demo.py

## Trwały checkpoint SQLite

Funkcja build_hitl_graph zapisuje checkpoint HitL w pliku
checkpoints.sqlite. Pauza operatora przetrwa zakończenie procesu.

Start sprawy i pauza:

    uv run python hitl_start.py

Wznowienie w osobnym procesie:

    uv run python hitl_resume.py

Pliki *.sqlite są ignorowane przez Git.

## Topiki AQI Fazy 0

Skrypt create_topics.sh tworzy idempotentnie 8 topiców:

- aqi.ingest.raw.v1 — 3 partycje, retencja 7 dni,
- aqi.ingest.validated.v1 — 3 partycje, retencja 7 dni,
- aqi.quality.rejected.v1 — 1 partycja, retencja 30 dni,
- aqi.detection.events.v1 — 3 partycje, retencja 30 dni,
- aqi.hitl.decisions.v1 — 1 partycja, retencja 90 dni,
- aqi.publication.approved.v1 — 1 partycja, retencja 30 dni,
- aqi.audit.events.v1 — 1 partycja, retencja 7 dni,
- aqi.dlq.v1 — 1 partycja, retencja 30 dni.

Uruchomienie:

    ./create_topics.sh

Kafka jest transportem i buforem zdarzeń, nie magazynem WORM.

## Kontrakty JSON schemas/v1

Katalog schemas/v1 zawiera kontrakty JSON Schema 2020-12:

- envelope.schema.json — wspólna koperta zdarzenia,
- ingest-raw.schema.json — surowy pomiar PM10,
- detection-event.schema.json — wynik detekcji,
- hitl-decision.schema.json — decyzja operatora,
- audit-event.schema.json — zdarzenie audytowe,
- dlq-event.schema.json — zdarzenie DLQ.

Moduł schemas.py udostępnia funkcję validate_event(event).
Walidator wymusza zgodność flagi is_simulation w kopercie i payloadzie,
jawny status sąsiadów oraz brak automatycznej klasyfikacji ATTACK.
Czas detekcji i czas reakcji HitL są osobnymi polami.

## Przepływ Kafka → walidacja → HitL SQLite

Producent tworzy zdarzenie zgodne z kontraktami schemas/v1
i waliduje je przed wysłaniem na topic aqi.ingest.raw.v1.
Konsument waliduje zdarzenie po odebraniu, uruchamia graf HitL
z checkpointem SQLite i zatwierdza offset Kafki dopiero po zapisaniu pauzy.
Identyfikatorem sprawy jest event_id użyty jako thread_id.

Start przepływu:

    uv run python producer.py
    uv run python consumer.py

Wznowienie sprawy:

    uv run python hitl_resume.py THREAD_ID --decision ESCALATE --operator rafal

## Audyt SHA-256

Moduł audit.py liczy hash SHA-256 z kanonicznego JSON payloadu.
Producent zapisuje hash w polu integrity.payload_sha256.
Konsument weryfikuje hash przed przetworzeniem zdarzenia.
Zmiana payloadu po policzeniu hasha powoduje błąd integralności.

Funkcja build_audit_event tworzy zdarzenie audytowe zgodne
z kontraktami schemas/v1 i łączy rekordy przez previous_hash
oraz record_hash.

SHA-256 zapewnia wykrywanie zmian danych. Nie zastępuje podpisu
Ed25519, zarządzania kluczami ani osobnego magazynu WORM.

## Podpis Ed25519

Moduł signing.py podpisuje zdarzenia AQI kluczem Ed25519.
Producent podpisuje kanoniczną treść zdarzenia wraz z hashem SHA-256.
Konsument weryfikuje podpis kluczem publicznym przed przetworzeniem.

Generowanie lokalnych kluczy symulatora:

    uv run python generate_keys.py

Klucze znajdują się w katalogu secrets/ i są ignorowane przez Git.
Klucz prywatny nigdy nie trafia do repozytorium.
W środowisku docelowym klucze powinny być zarządzane przez
dedykowany system zarządzania sekretami, rotację i odwoływanie kluczy.

## Lokalny audyt WORM

WORM oznacza Write Once, Read Many: zapisz raz, odczytuj wielokrotnie.
Moduł worm.py zapisuje rekordy audytowe w trybie append-only
do pliku audit-worm.jsonl. Każdy rekord zawiera previous_hash
i record_hash, tworząc łańcuch hashy. Zmiana starego rekordu
powoduje błąd weryfikacji.

Konsument dopisuje rekord HITL_PAUSED po zatrzymaniu sprawy
na decyzji operatora. Plik audit-worm.jsonl jest ignorowany przez Git.

To lokalny prototyp mechanizmu WORM. Środowisko docelowe wymaga
osobnego magazynu z retencją, kontrolą dostępu i ochroną przed usunięciem.
Kafka pełni rolę transportu zdarzeń, nie magazynu WORM.

## Obsługa błędów i DLQ

DLQ oznacza Dead Letter Queue, czyli kolejkę zdarzeń,
których konsument nie mógł poprawnie przetworzyć.

Konsument wysyła na topic aqi.dlq.v1 zdarzenia z błędnym JSON,
niezgodnością kontraktu schemas/v1, błędnym hashem SHA-256
albo błędnym podpisem Ed25519. Zdarzenie DLQ zawiera oryginalny
topic, partycję, offset, grupę konsumenta, kod błędu i liczbę prób.

Offset oryginalnej wiadomości jest zatwierdzany dopiero po skutecznej
publikacji do DLQ albo po zapisaniu pauzy HitL i rekordu WORM.

## Raport stanu Fazy 0

Aktualny raport stanu projektu znajduje się w pliku STATUS_FAZA0.md.

## Zapis decyzji HitL do WORM

Po wznowieniu sprawy skrypt hitl_resume.py buduje zdarzenie decyzji
zgodne z kontraktami schemas/v1 i dopisuje do WORM rekord
HITL_DECISION_APPROVE, HITL_DECISION_REJECT albo HITL_DECISION_ESCALATE.
Czas reakcji HitL jest liczony osobno od czasu detekcji.

## Publikacja decyzji HitL na topic

Po wznowieniu sprawy decyzja operatora jest publikowana
na topic aqi.hitl.decisions.v1 z kluczem case_id.
Publikacja wymaga potwierdzenia brokera Kafki.
Dopiero potem rekord decyzji jest dopisywany do WORM.

## Publikacja zatwierdzonych danych

Po decyzji HitL APPROVE zatwierdzone dane są publikowane
na topic aqi.publication.approved.v1 z kluczem station_id.
Publikacja wymaga rzeczywistego pomiaru PM10.
Brak pomiaru null oraz decyzje REJECT i ESCALATE nie publikują danych.

Producent testowy może wysłać pomiar:

    uv run python producer.py --pm10 42.5

## Zapis zatwierdzonych danych do TimescaleDB

Laboratoryjna TimescaleDB działa jako usługa timescale
w Docker Compose na adresie 127.0.0.1:55433.
Dane logowania znajdują się w ignorowanym pliku secrets/timescale.env.

Po decyzji HitL APPROVE zatwierdzony pomiar jest publikowany
do Kafki i zapisywany idempotentnie do hypertabeli
approved_measurements. Kluczem idempotencji jest event_id publikacji.

## Zdarzenia detekcji

Po klasyfikacji grafu konsument publikuje zdarzenie detekcji
na topic aqi.detection.events.v1 z kluczem station_id.
Zdarzenie zawiera klasyfikację, detected_at, detection_delay_ms,
flagę symulacji i kod przyczyny. Czas detekcji jest mierzony
osobno od czasu reakcji HitL.

## Ewaluacja L1 oraz L1+L2

Laboratoryjna ewaluacja na jawnie oznaczonym zbiorze syntetycznym
jest opisana w EVALUATION_L1_L2.md.
L1 używa progu PM10, a L1+L2 dodaje korelację sąsiedzką.
Brak sąsiadów daje UNKNOWN i jest raportowany osobno.
Wynik syntetyczny nie zastępuje ewaluacji na danych rzeczywistych.

## Rotacja i odwoływanie kluczy Ed25519

Rejestr kluczy laboratoryjnych znajduje się w ignorowanym pliku
secrets/key-registry.json. Klucze mają status ACTIVE, ROTATED
albo REVOKED oraz okres ważności. Producent podpisuje aktywnym
kluczem i zapisuje integrity.key_id. Konsument odrzuca podpisy
kluczem odwołanym, nieznanym albo użytym po rotacji.

Administracja:

    uv run python key_admin.py list
    uv run python key_admin.py rotate
    uv run python key_admin.py revoke KEY_ID --reason "powód"

## Rzeczywiste dane PM10 z GIOŚ

Adapter gios_adapter.py pobiera jednogodzinne dane PM10
z oficjalnego API GIOŚ pjp-api/v1 dla stacji Słupsk
PmSlupKniazi, stanowisko 16071.
Brak pomiaru pozostaje null, dane mają is_simulation false,
a neighbour_status UNKNOWN do czasu korelacji sąsiedzkiej.

Podgląd najnowszego dostępnego pomiaru:

    uv run python gios_adapter.py --latest-available

Publikacja do Kafki:

    uv run python gios_adapter.py --latest-available --publish

## Korelacja sąsiedzka GIOŚ

Adapter GIOŚ porównuje pomiar Słupska z pomiarami PM10
z tej samej godziny dla Gdyni, Sopotu i Gdańska.
Co najmniej dwóch sąsiadów z wartością daje neighbour_status OK.
Brak danych sąsiadów daje UNKNOWN.
Mediana sąsiadów jest pokazywana w CLI adaptera.

## Harmonogram pobierania GIOŚ

Timer użytkownika systemd magister-gios.timer uruchamia
pobieranie danych GIOŚ co godzinę o minucie 10.
Usługa publikuje nowy pomiar do Kafki i przetwarza go konsumentem.
Plik secrets/gios-state.json chroni przed duplikatem tego samego
slotu godzinowego.

Instalacja:

    ./install_gios_timer.sh

## Ewaluacja na rzeczywistych danych GIOŚ

Raport EVALUATION_REAL_GIOS.md opisuje wstępną ewaluację
L1 oraz L1+L2 na rzeczywistych danych PM10 z GIOŚ.
Etykiety są słabe i regułowe, a wynik zawiera bootstrap CI.
Nie zastępuje to niezależnego ground truth eksperckiego.
