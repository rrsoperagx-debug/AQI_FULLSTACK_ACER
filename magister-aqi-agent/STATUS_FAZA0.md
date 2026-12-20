# Raport stanu projektu Fazy 0 — magister-aqi-agent

Data: 19 grudnia 2026
Środowisko: Kubuntu, Python 3.12 przez uv, LangGraph, Kafka, TimescaleDB
Repozytorium: wyłącznie lokalne, gałąź master, bez git push

## Wniosek

Działa lokalny rdzeń Fazy 0 architektury Zero Trust AQI:
zdarzenie PM10 jest podpisywane, walidowane, klasyfikowane,
zatrzymywane w Human-in-the-Loop, audytowane w WORM,
a po decyzji APPROVE publikowane i zapisywane do TimescaleDB.
Projekt obsługuje dane symulowane oraz rzeczywiste dane PM10 z GIOŚ.

Testy: 55/55.
Ostatni commit: 45cba04.

## Przepływ zdarzenia

1. Producent symulatora albo adapter GIOŚ tworzy zdarzenie schemas/v1.
2. Zdarzenie otrzymuje hash SHA-256 i podpis Ed25519.
3. Zdarzenie trafia na topic aqi.ingest.raw.v1.
4. Konsument waliduje kontrakt, hash, podpis i status klucza.
5. Błędne zdarzenia trafiają na aqi.dlq.v1 z kodem błędu.
6. Poprawne zdarzenie uruchamia graf LangGraph.
7. Graf klasyfikuje pomiar deterministycznie, bez LLM jako sędziego.
8. Konsument publikuje zdarzenie detekcji na aqi.detection.events.v1.
9. Sprawa zatrzymuje się w węźle hitl_review.
10. Checkpoint SQLite zachowuje pauzę po restarcie procesu.
11. Konsument dopisuje rekord HITL_PAUSED do WORM.
12. Offset Kafki jest zatwierdzany dopiero po pauzie HitL i WORM
    albo po skutecznej publikacji do DLQ.
13. Operator podejmuje decyzję APPROVE, REJECT albo ESCALATE.
14. Decyzja jest publikowana na aqi.hitl.decisions.v1.
15. Decyzja jest dopisywana do WORM jako HITL_DECISION_*.
16. Tylko APPROVE z rzeczywistym pomiarem PM10 publikuje dane
    na aqi.publication.approved.v1.
17. Zatwierdzony pomiar jest zapisywany idempotentnie
    do hypertabeli approved_measurements w TimescaleDB.

## Moduły

- agent.py — deterministyczny graf LangGraph, HitL, checkpoint SQLite.
- producer.py — producent zdarzeń symulowanych PM10, opcja --pm10.
- gios_adapter.py — adapter rzeczywistych danych PM10 z GIOŚ.
- gios_schedule.py — harmonogram pobierania GIOŚ z deduplikacją.
- deploy/systemd — usługa i timer użytkownika systemd.
- consumer.py — konsument Kafka, walidacja, detekcja, HitL, WORM, DLQ.
- schemas.py i schemas/v1 — kontrakty JSON Schema 2020-12.
- audit.py — kanoniczny JSON, SHA-256, łańcuch hashy audytu.
- signing.py — podpis i weryfikacja Ed25519.
- key_registry.py i key_admin.py — rotacja i odwoływanie kluczy.
- worm.py — lokalny append-only magazyn audytu WORM.
- dlq.py — publikacja błędnych zdarzeń do DLQ.
- detection.py — zdarzenia detekcji na topic Kafki.
- decision.py — zdarzenie decyzji HitL i publikacja na topic.
- publication.py — publikacja zatwierdzonych danych po APPROVE.
- storage.py — zapis zatwierdzonych pomiarów do TimescaleDB.
- evaluation.py — laboratoryjna ewaluacja L1 oraz L1+L2.
- real_evaluation.py — wstępna ewaluacja na rzeczywistych danych GIOŚ.
- hitl_start.py i hitl_resume.py — start i wznowienie sprawy HitL.
- create_topics.sh — idempotentne tworzenie topiców AQI.
- compose.yaml — Kafka KRaft i laboratoryjna TimescaleDB.

## Topiki Kafka

- aqi.ingest.raw.v1 — surowe zdarzenia wejściowe, 3 partycje, 7 dni.
- aqi.ingest.validated.v1 — zdarzenia po walidacji, 3 partycje, 7 dni.
- aqi.quality.rejected.v1 — odrzucenia jakości, 1 partycja, 30 dni.
- aqi.detection.events.v1 — zdarzenia detekcji, 3 partycje, 30 dni.
- aqi.hitl.decisions.v1 — decyzje operatora, 1 partycja, 90 dni.
- aqi.publication.approved.v1 — zatwierdzone dane, 1 partycja, 30 dni.
- aqi.audit.events.v1 — zdarzenia audytu, 1 partycja, 7 dni.
- aqi.dlq.v1 — błędne zdarzenia, 1 partycja, 30 dni.

Replikacja laboratoryjna: 1.
Kafka jest transportem i buforem zdarzeń, nie magazynem WORM.

## Niezmienniki AQI

- Brak pomiaru PM10 to null, nigdy 0.
- Brak stacji sąsiednich wymusza UNKNOWN.
- Anomalia statystyczna nie jest automatycznie atakiem.
- Symulacja jest jawnie oznaczona flagą is_simulation.
- Rzeczywiste dane GIOŚ mają is_simulation false.
- Czas detekcji jest mierzony osobno od czasu reakcji HitL.
- Kafka nie pełni roli magazynu WORM.
- LLM tylko opisuje incydent; klasyfikację wykonuje graf deterministyczny.
- Publikacja danych wymaga decyzji APPROVE i rzeczywistego pomiaru PM10.
- Decyzje REJECT i ESCALATE nie publikują danych.
- Sekrety, klucze i pliki .env nie trafiają do Git.

## Rzeczywiste dane GIOŚ

Adapter pobiera jednogodzinne dane PM10 z oficjalnego API GIOŚ
pjp-api/v1 dla stacji Słupsk PmSlupKniazi, stanowisko 16071.
Korelacja sąsiedzka porównuje tę samą godzinę pomiaru
dla Gdyni, Sopotu i Gdańska.
Co najmniej dwóch sąsiadów z wartością daje neighbour_status OK.
Brak danych sąsiadów daje UNKNOWN.
Mediana sąsiadów jest pokazywana w CLI adaptera.
Timer magister-gios.timer pobiera dane co godzinę o minucie 10.
Plik secrets/gios-state.json chroni przed duplikatem slotu godzinowego.

## Ewaluacja L1 oraz L1+L2

Laboratoryjna ewaluacja na jawnie oznaczonym zbiorze syntetycznym
500 próbek jest opisana w EVALUATION_L1_L2.md.
L1: Precision 0,500, FPR 0,667.
L1+L2: Precision 1,000, FPR 0,000, UNKNOWN 100.
Wynik syntetyczny nie zastępuje ewaluacji na danych rzeczywistych.
Raport EVALUATION_REAL_GIOS.md opisuje wstępną ewaluację
na rzeczywistych danych PM10 z GIOŚ, z jawnymi etykietami słabymi
i bootstrap CI dla F1. Nie jest to pełny ground truth ekspercki.

## Klucze Ed25519

Rejestr kluczy laboratoryjnych znajduje się w ignorowanym pliku
secrets/key-registry.json.
Klucze mają status ACTIVE, ROTATED albo REVOKED oraz okres ważności.
Producent zapisuje integrity.key_id.
Konsument odrzuca podpisy kluczem odwołanym, nieznanym
albo użytym po rotacji. Okres ważności jest sprawdzany
po czasie ingestii zdarzenia.

## TimescaleDB

Laboratoryjna TimescaleDB działa jako kontener magister-timescale
na adresie 127.0.0.1:55433.
Dane logowania znajdują się w ignorowanym pliku secrets/timescale.env.
Zatwierdzone pomiary trafiają do hypertabeli approved_measurements.
Idempotencja zapisu opiera się na event_id publikacji.
Istniejąca baza aqi-db na porcie 55432 nie została zmieniona.

## Commity lokalne

- 4dc53e4 feat: add LangGraph AQI agent with local Ollama and Kafka
- af1d384 feat: add checkpoint and human-in-the-loop review
- cb569d3 feat: add persistent SQLite checkpoint for HitL
- f233f72 feat: add AQI phase 0 Kafka topics
- e450afa feat: add AQI JSON schema contracts v1
- 1c910e6 feat: connect Kafka consumer to persistent HitL
- f7eeb22 feat: add SHA-256 audit integrity for AQI events
- 8ab679c feat: add Ed25519 signatures for AQI events
- ed581d9 feat: add local append-only WORM audit store
- 0faa662 feat: add DLQ handling for invalid AQI events
- d68e4b6 docs: add phase 0 project status report
- b458a8b feat: append HitL decisions to WORM audit
- 393cd2e feat: publish HitL decisions to Kafka topic
- bbdf29c feat: publish approved AQI data after HitL
- b5224e7 feat: store approved AQI measurements in TimescaleDB
- 954a986 docs: update phase 0 status after TimescaleDB
- 3e024c8 feat: publish AQI detection events to Kafka topic
- 0854284 feat: add synthetic L1 and L1+L2 evaluation
- b03209e feat: add Ed25519 key rotation and revocation
- 88519d9 test: verify producer signature with key registry
- 3bb5313 feat: add GIOŚ PM10 adapter for Słupsk
- d1d8444 feat: add GIOŚ neighbour correlation for PM10
- ac2e06b fix: verify key validity at ingestion time
- df678fa chore: ignore SQLite WAL files
- dc23eca docs: update phase 0 status after GIOŚ integration
- 50de09a fix: make approved measurements hypertable compatible
- 017b419 feat: schedule hourly GIOŚ PM10 ingestion
- 5a4d541 docs: update phase 0 status after GIOŚ schedule
- 45cba04 feat: add real GIOŚ PM10 evaluation

## Ograniczenia prototypu

- Jedna lokalna instancja Kafki, bez wysokiej dostępności.
- Jedna laboratoryjna TimescaleDB, bez replikacji i backupu produkcyjnego.
- Lokalny plik JSONL jako prototyp WORM, bez retencji prawnej
  i twardej ochrony przed usunięciem.
- Rejestr kluczy laboratoryjny, bez HSM i produkcyjnego PKI.
- Brak produkcyjnego zarządzania tożsamościami i politykami Zero Trust.
- Ewaluacja rzeczywista używa etykiet słabych, bez ground truth eksperckiego.
- Korelacja sąsiedzka używa trzech stacji trójmiejskich dla Słupska.
- Harmonogram działa lokalnie przez timer użytkownika systemd.
- Architektura poprzedza Kubernetes; wdrożenie klastrowe jest późniejszym etapem.

## Następne kroki

1. Dłuższa ewaluacja rzeczywista z niezależnym ground truth.
2. Produkcyjny magazyn WORM z retencją i kontrolą dostępu.
3. Tożsamości, polityki Zero Trust i produkcyjne PKI.
4. Dopiero potem Kubernetes dla projektu.

## Bramka jakości

Moduł jest zamykany dopiero po testach, weryfikacji end-to-end,
aktualizacji dokumentacji i commicie lokalnym.
Obowiązuje WIP = 1: jeden aktywny moduł naraz.
