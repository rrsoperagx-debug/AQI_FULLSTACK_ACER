# Ewaluacja na rzeczywistych danych GIOŚ

Data: 19 grudnia 2026
Źródło: oficjalne API GIOŚ pjp-api/v1
Stacja: Słupsk PmSlupKniazi, stanowisko PM10 16071
Sąsiedzi: Gdynia, Sopot, Gdańsk
Próbki: 67

## Etykiety słabe

To nie jest pełny ground truth ekspercki.
Etykiety są regułowe i jawne:

- brak pomiaru PM10 jako anomalia jakości,
- wysoki PM10 Słupska przy niskiej medianie sąsiadów jako anomalia izolowana,
- wysoki PM10 Słupska przy wysokiej medianie sąsiadów jako epizod regionalny,
- pozostałe pomiary jako brak anomalii,
- brak sąsiadów jako UNKNOWN w L1+L2.

## Scenariusze

- real_missing_measurement: 1
- real_normal: 66

## Wyniki

| Wariant | TP | FP | TN | FN | UNKNOWN | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 | 1 | 0 | 66 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| L1+L2 | 1 | 0 | 66 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |

Bootstrap F1 95% CI:
- L1: 0.000–1.000, średnia 0.650
- L1+L2: 0.000–1.000, średnia 0.650

## Ograniczenia

- Dane są rzeczywiste, ale etykiety są słabe i regułowe.
- Krótki okres obserwacji nie zastępuje zbioru walidacyjnego.
- Do pracy magisterskiej potrzebny jest dłuższy okres,
  niezależne etykietowanie incydentów i podział bez wycieku.
- Wynik pokazuje zachowanie reguł L1 i L1+L2,
  a nie ostateczną skuteczność produkcyjną.
