# Walidacja magnitud dryfu PM10

Data: 21 grudnia 2026
Źródło baseline: oficjalne API GIOŚ pjp-api/v1
Stały próg odchylenia względem mediany sąsiadów:
15 µg/m³

## Protokół

Dla każdej magnitudy użyto tego samego rzeczywistego baseline 8 stacji,
tego samego manifestu wstrzyknięć i tego samego chronologicznego podziału
kalibracja/test. Próg odchylenia nie był kalibrowany osobno dla magnitudy.
Wyniki dotyczą wyłącznie części testowej.

## Wyniki

| Dryf µg/m³ | Test | L1+L2 Precision | L1+L2 Recall | L1+L2 F1 | L1+L2 FPR | Odchylenie Precision | Odchylenie Recall | Odchylenie F1 | Odchylenie FPR | Coverage |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 255 | 0.899 | 0.650 | 0.755 | 0.100 | 0.902 | 0.675 | 0.772 | 0.100 | 0.835 |
| 10 | 255 | 0.901 | 0.667 | 0.766 | 0.100 | 0.904 | 0.691 | 0.783 | 0.100 | 0.835 |
| 15 | 255 | 0.915 | 0.789 | 0.847 | 0.100 | 0.930 | 0.967 | 0.948 | 0.100 | 0.835 |
| 20 | 255 | 0.917 | 0.805 | 0.857 | 0.100 | 0.932 | 1.000 | 0.965 | 0.100 | 0.835 |
| 25 | 255 | 0.922 | 0.862 | 0.891 | 0.100 | 0.932 | 1.000 | 0.965 | 0.100 | 0.835 |
| 30 | 255 | 0.924 | 0.894 | 0.909 | 0.100 | 0.932 | 1.000 | 0.965 | 0.100 | 0.835 |

## Interpretacja

Dryf mniejszy od progu odchylenia powinien być wykrywany słabiej albo wcale
przez samą regułę odchylenia. Dryf równy progowi jest przypadkiem granicznym.
Większe magnitudy pokazują, czy poprawa Recall utrzymuje się bez wzrostu FPR.

## Ograniczenia

- To jest kontrolowany ground truth wstrzyknięć, nie ground truth ekspercki.
- Baseline rzeczywisty jest traktowany jako negatywny w scenariuszu control.
- Magnitudy są stałymi przesunięciami względem mediany sąsiadów, a nie
  modelem fizycznego dryfu czujnika w czasie.
- Wynik nie dowodzi wykrywania rzeczywistych ataków ani skuteczności
  produkcyjnej.
