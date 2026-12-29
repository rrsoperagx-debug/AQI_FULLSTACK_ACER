# Tabela rdzenia ewaluacji

- Raport offline: `EVALUATION_GROUND_TRUTH.md` SHA-256 `377c796af47e74a86f5931a96c806b8a7a20dc02b4cd1366d156c11b32599ece`
- Raport live: `../docs/evaluation/live-telemetry-report.json` SHA-256 `cf1a3c78a86c51e1637a7501fc8047bdf79f42683af0b274b49693365ff20e20`
- Host live: rrs-aspireal1654p, commit kodu: da91708671d44cc198307b3bd00b02812fc58714
- Raport HitL: `../docs/evaluation/hitl-report.json` SHA-256 `df88a80b01548a9467d8de2202a3d7b16b3e3323a6799444f7c4a9ae31d4181e`
- Ustka nie ma stacji PM10 w rejestrze; podklastra Słupsk–Ustka nie raportujemy.

| # | Warstwa | Metryka | Kryterium | Wynik | N | Spełnione? | Uwagi |
|---|---|---|---|---|---:|---|---|
| 1 | L1 | Precision | > 0,90 | 0,753 | 239 | Nie | TP=146, FP=48, TN=32, FN=13, UNKNOWN=0, coverage=1,000 |
| 2 | L1 | Recall | > 0,85 | 0,918 | 239 | Tak |  |
| 3 | L1 | F1 | > 0,87 | 0,827 | 239 | Nie | Bootstrap F1 95% CI 0.784–0.869 |
| 4 | L1 | FPR | < 5% | 0,600 | 239 | Nie |  |
| 5 | L1+L2 | Precision | > 0,90 | 0,939 | 239 | Tak | TP=93, FP=6, TN=74, FN=25, UNKNOWN=41, coverage=0,828 |
| 6 | L1+L2 | Recall | > 0,85 | 0,788 | 239 | Nie |  |
| 7 | L1+L2 | F1 | > 0,87 | 0,857 | 239 | Nie | Bootstrap F1 95% CI 0.806–0.902 |
| 8 | L1+L2 | FPR | < 5% | 0,075 | 239 | Nie |  |
| 9 | L1+L2+odchylenie | Precision | > 0,90 | 0,949 | 239 | Tak | TP=112, FP=6, TN=74, FN=6, UNKNOWN=41, coverage=0,828 |
| 10 | L1+L2+odchylenie | Recall | > 0,85 | 0,949 | 239 | Tak |  |
| 11 | L1+L2+odchylenie | F1 | > 0,87 | 0,949 | 239 | Tak | Bootstrap F1 95% CI 0.917–0.975 |
| 12 | L1+L2+odchylenie | FPR | < 5% | 0,075 | 239 | Nie |  |
| 13 | Wykrywanie | Detection Delay | max < 10 s | p50 1,92 ms, p95 2,48 ms, max 2,82 ms | 100 | Tak | Ścieżka deterministyczna, bez Kafki, LLM i HitL |
| 14 | Integralność | Bramka DLQ `aqi.dlq.v1` | 100% odrzuconych | 6/6, false_bypasses=0 | 6 | Tak | Scenariusze: INVALID_JSON, SCHEMA_VIOLATION, INVALID_INTEGRITY, INVALID_SIGNATURE, UNKNOWN_EVENT_TYPE, SIMULATION_MISMATCH |
| 15 | Integralność | SHA-256 + WORM | 100% zweryfikowanych, manipulacja wykryta | 100/100, tamper=True | 100 | Tak | Lokalny append-only JSONL, nie retencja prawna |
| 24 | HitL | Czas pauza–decyzja | Raportowany odrębnie | p50 67,04 ms, p95 69,65 ms, max 71,77 ms | 60 | Opisowo | Symulowane opóźnienie operatora 0.05 s, narzut wznowienia p50 5,73 ms |
| 25 | HitL | Odsetek spraw HitL | Raportowany opisowo | 0,600 (60/100) | 100 | Opisowo | Zależy od miksu scenariuszy korpusu |
