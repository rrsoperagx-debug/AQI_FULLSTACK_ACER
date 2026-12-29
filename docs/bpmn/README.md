# Pakiet diagramów BPMN 2.0 / Mermaid (v2) — AQI Zero Trust (Gdańsk, Gdynia, Sopot, Słupsk)

## Zmiany w wersji v2
- Zsynchronizowano nazwę tematu błędnych komunikatów z implementacją: `aqi.dlq.v1` (DLQ — kolejka odrzuconych komunikatów) .
- Zaktualizowano identyfikatory węzłów BPMN (`Task_DLQ`, `EndEvent_DLQ`, `Flow_DLQ_End`) i etykiety w obu wariantach Mermaid.

## Zawartość paczki
1. `aqi_zero_trust_kafka_worm_hitl.bpmn` — pełny, zwalidowany plik BPMN 2.0 XML (z układem graficznym `BPMNDI` i 4 torami odpowiedzialności) gotowy do otwarcia w **Camunda Modeler**, **demo.bpmn.io** oraz **Draw.io**.
2. `aqi_flow_skrocony.mmd` — Wersja A (skrócony przepływ Mermaid do szybkiego podglądu w Obsidian / Overleaf / GitHub).
3. `aqi_flow_tory.mmd` — Wersja B (pełny diagram Mermaid z 4 torami odpowiedzialności).

## Instrukcja eksportu do pracy magisterskiej (wektorowo, bez utraty jakości)
- **Camunda Modeler / demo.bpmn.io:** Otwórz `aqi_zero_trust_kafka_worm_hitl.bpmn` -> `File -> Export as SVG` (zalecane do Overleaf/LaTeX i Worda) lub `PNG` (min. 300 DPI).
- **Obsidian:** Wklej zawartość pliku `.mmd` w blok ` ```mermaid ` ... ` ``` `.
- **Draw.io:** `Arrange -> Insert -> Advanced -> Mermaid` (dla plików `.mmd`) lub bezpośredni import `.bpmn`.

## Gotowe podpisy rysunków
- **Wersja A:** *Rys. X. Uproszczony przepływ przetwarzania zdarzeń telemetrycznych PM10 w architekturze Zero Trust z rozdzieleniem warstwy transportowej Apache Kafka (w tym kolejki odrzuconych komunikatów aqi.dlq.v1), detekcji L1/L2, niezmiennego audytu WORM oraz pętli HitL (opracowanie własne).*
- **Wersja B / C:** *Rys. Y. Model procesu BPMN 2.0 weryfikacji, transportu i audytu telemetrii AQI dla pięciu ośrodków miejskich z zaznaczeniem granicy technicznego czasu detekcji DD/MTTD i czasu reakcji operatora HitL (opracowanie własne).*

## Sumy kontrolne SHA-256 (v2)
- `aqi_zero_trust_kafka_worm_hitl.bpmn`: `8cb2e4eb9f34ad5d3e59280bda66458ef3d1ff4c4b355daa3f66be0a85590f42`
- `aqi_flow_skrocony.mmd`: `585cb96a24c0021719e8a5b133cc9c28c2544e512ac70d8cec173a0fbc362f9e`
- `aqi_flow_tory.mmd`: `ac7dcbb565aa0d009b978579575bc6424ef25066eb79ffd344494dadd8ab6ea1`
