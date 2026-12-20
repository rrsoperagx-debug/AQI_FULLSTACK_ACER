# Ewaluacja L1 oraz L1+L2

Data: 19 grudnia 2026
Zbiór: syntetyczny, seed 42, 500 próbek
Status: wynik laboratoryjny, nie wynik empiryczny na danych rzeczywistych

## Scenariusze

- normal — poprawny pomiar i poprawni sąsiedzi
- regional_high_pm10 — wysoki PM10 potwierdzony przez sąsiadów
- isolated_spike — wysoki PM10 bez potwierdzenia sąsiadów
- missing_measurement — brak pomiaru PM10 null
- unknown_neighbours — brak danych sąsiedzkich, wynik UNKNOWN

## Wyniki

| Wariant | TP | FP | TN | FN | UNKNOWN | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 | 200 | 200 | 100 | 0 | 0 | 0.500 | 1.000 | 0.667 | 0.667 |
| L1+L2 | 200 | 0 | 200 | 0 | 100 | 1.000 | 1.000 | 1.000 | 0.000 |

## Interpretacja

L1 traktuje każdy wysoki PM10 jako anomalię, także regionalny epizod
potwierdzony przez sąsiadów. L1+L2 ogranicza fałszywe alarmy,
gdy sąsiedzi potwierdzają wysoki poziom. Brak sąsiadów daje UNKNOWN
i nie jest liczony jako poprawna ani błędna klasyfikacja binarna.

## Ograniczenia

- Dane są syntetyczne i jawnie oznaczone.
- Próg PM10 50 µg/m³ jest parametrem laboratoryjnym.
- Wynik nie dowodzi skuteczności na rzeczywistych danych PM10.
- Do pracy magisterskiej potrzebny jest zbiór rzeczywisty,
  ground truth, podział bez wycieku i miara niepewności.
