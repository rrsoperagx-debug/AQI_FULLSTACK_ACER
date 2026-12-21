# Ewaluacja z kontrolowanym ground truth

Data: 21 grudnia 2026
Źródło baseline: oficjalne API GIOŚ pjp-api/v1
Stacje: PmGdaGrunwal, PmGdaLaweWzg, PmGdaLeczkow, PmGdaPowWars, PmGdaWyzwole, PmGdyPorebsk, PmSlupKniazi, PmSopBiPlowc
Rekordy: 471
Kalibracja: 232 rekordów,
2026-12-19 00:00:00 – 2026-12-20 04:00:00
Test: 239 rekordów,
2026-12-20 05:00:00 – 2026-12-21 10:00:00
Próg kalibrowany wyłącznie na części kalibracyjnej:
45 µg/m³
Próg odchylenia względem mediany sąsiadów kalibrowany wyłącznie
na części kalibracyjnej:
15 µg/m³

## Protokół ground truth

Etykieta pochodzi z manifestu kontrolowanego wstrzyknięcia do rzeczywistego
baseline PM10. Klasyfikator nie widzi scenariusza ani informacji o modyfikacji.
Podział jest chronologiczny, więc część testowa nie uczestniczy w kalibracji
progu. Każdy rekord ma skrót SHA-256 manifestu stacji, slotu i scenariusza.

Scenariusze:

- control: 79
- isolated_spike: 79
- missing_measurement: 78
- regional_high_pm10: 79
- subtle_drift: 78
- unknown_neighbours: 78

- `control` — rzeczywisty pomiar bez wstrzyknięcia, etykieta negatywna.
- `regional_high_pm10` — wysoki PM10 z wysokim kontekstem sąsiadów,
  etykieta negatywna.
- `isolated_spike` — PM10 wyższy od mediany sąsiadów o 80 µg/m³,
  etykieta pozytywna.
- `subtle_drift` — PM10 wyższy od mediany sąsiadów o 15 µg/m³,
  etykieta pozytywna i celowo trudna dla progu bezwzględnego.
- `missing_measurement` — PM10 ustawiony na `null`, etykieta pozytywna.
- `unknown_neighbours` — wysoki PM10 bez sąsiadów, etykieta pozytywna;
  klasyfikator ma zwrócić `UNKNOWN`, co obniża coverage.

## Wyniki wyłącznie na części testowej

| Wariant | TP | FP | TN | FN | UNKNOWN | Precision | Recall | F1 | FPR | Coverage | Bootstrap F1 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1, próg 50 | 146 | 48 | 32 | 13 | 0 | 0.753 | 0.918 | 0.827 | 0.600 | 1.000 | 0.784–0.869 |
| L1+L2, próg 50 | 93 | 6 | 74 | 25 | 41 | 0.939 | 0.788 | 0.857 | 0.075 | 0.828 | 0.806–0.902 |
| L1+L2, próg kalibrowany | 91 | 7 | 73 | 27 | 41 | 0.929 | 0.771 | 0.843 | 0.087 | 0.828 | 0.785–0.889 |
| L1+L2+odchylenie | 112 | 6 | 74 | 6 | 41 | 0.949 | 0.949 | 0.949 | 0.075 | 0.828 | 0.917–0.975 |

## Interpretacja

Porównanie oddziela efekt korelacji sąsiedzkiej L2, kalibracji progu
bezwzględnego i detekcji odchylenia względem mediany sąsiadów.
`UNKNOWN` nie jest liczony jako poprawna klasyfikacja; jego koszt pokazuje
coverage. Wariant odchylenia ma wykrywać scenariusz `subtle_drift`, ale jego
kosztem mogą być fałszywe alarmy dla rzeczywistych różnic lokalnych.

## Ograniczenia

- To jest kontrolowany ground truth wstrzyknięć, nie ground truth ekspercki.
- Baseline rzeczywisty jest traktowany jako negatywny w scenariuszu control;
  nieoznakowana rzeczywista anomalia mogłaby zaburzyć etykietę.
- Kontekst regionalny jest transformacją kontrolowaną, a nie osobnym
  pomiarem eksperckim.
- Bootstrap próbek nie modeluje pełnej zależności czasowej i przestrzennej.
- Wstrzyknięty `subtle_drift` ma dokładnie 15 µg/m³, a kalibracja wybrała
  próg odchylenia 15 µg/m³; wynik wariantu odchylenia jest więc optymistyczny
  i wymaga walidacji dla innych magnitud dryfu.
- Wynik nie dowodzi wykrywania rzeczywistych ataków ani skuteczności
  produkcyjnej.
