import json
import random
import statistics
from pathlib import Path

from evaluation import Sample, metrics, classify_l1, classify_l1_l2
from gios_adapter import NEIGHBOUR_SENSORS, SENSOR_ID, fetch_measurements


def measurements_by_time(measurements):
    return {
        item["Data"]: item.get("Wartość")
        for item in measurements
        if item.get("Data")
    }


def build_real_samples(size: int = 72) -> list[Sample]:
    slupsk = fetch_measurements(sensor_id=SENSOR_ID, size=size)
    neighbours = {
        station: measurements_by_time(fetch_measurements(sensor_id=sensor_id, size=size))
        for station, sensor_id in NEIGHBOUR_SENSORS.items()
    }

    samples = []
    for item in slupsk:
        time = item["Data"]
        pm10 = item.get("Wartość")
        neighbour_values = [
            values[time]
            for values in neighbours.values()
            if values.get(time) is not None
        ]
        neighbour_pm10 = (
            float(statistics.median(neighbour_values))
            if neighbour_values
            else None
        )
        neighbour_status = "OK" if len(neighbour_values) >= 2 else "UNKNOWN"

        if pm10 is None:
            scenario = "real_missing_measurement"
            is_anomaly = True
        elif neighbour_pm10 is None:
            scenario = "real_unknown_neighbours"
            is_anomaly = False
        elif pm10 > 50 and neighbour_pm10 <= 50:
            scenario = "real_isolated_high_pm10"
            is_anomaly = True
        elif pm10 > 50 and neighbour_pm10 > 50:
            scenario = "real_regional_high_pm10"
            is_anomaly = False
        else:
            scenario = "real_normal"
            is_anomaly = False

        samples.append(Sample(
            pm10_ug_m3=pm10,
            neighbour_pm10_ug_m3=neighbour_pm10,
            neighbour_status=neighbour_status,
            is_anomaly=is_anomaly,
            scenario=scenario,
        ))
    return samples


def bootstrap_f1(samples, classifier, seed=42, rounds=1000):
    if not samples:
        return {"mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    rng = random.Random(seed)
    values = []
    for _ in range(rounds):
        sample = [rng.choice(samples) for _ in samples]
        values.append(metrics(sample, classifier)["f1"])
    values.sort()
    return {
        "mean": statistics.mean(values),
        "ci95_low": values[int(0.025 * rounds)],
        "ci95_high": values[int(0.975 * rounds) - 1],
    }


def evaluate_real(size: int = 72) -> dict:
    samples = build_real_samples(size=size)
    scenarios = {}
    for sample in samples:
        scenarios[sample.scenario] = scenarios.get(sample.scenario, 0) + 1
    return {
        "dataset": {
            "kind": "real_gios_weak_labels",
            "source": "GIOŚ pjp-api/v1",
            "station": "PmSlupKniazi",
            "neighbours": sorted(NEIGHBOUR_SENSORS),
            "samples": len(samples),
            "scenarios": scenarios,
        },
        "l1": metrics(samples, classify_l1),
        "l1_l2": metrics(samples, classify_l1_l2),
        "bootstrap_f1": {
            "l1": bootstrap_f1(samples, classify_l1),
            "l1_l2": bootstrap_f1(samples, classify_l1_l2),
        },
    }


def write_report(path="EVALUATION_REAL_GIOS.md") -> dict:
    result = evaluate_real()
    l1 = result["l1"]
    l2 = result["l1_l2"]
    b1 = result["bootstrap_f1"]["l1"]
    b2 = result["bootstrap_f1"]["l1_l2"]
    scenarios = "\n".join(
        f"- {name}: {count}"
        for name, count in sorted(result["dataset"]["scenarios"].items())
    )
    text = f"""# Ewaluacja na rzeczywistych danych GIOŚ

Data: 19 grudnia 2026
Źródło: oficjalne API GIOŚ pjp-api/v1
Stacja: Słupsk PmSlupKniazi, stanowisko PM10 16071
Sąsiedzi: Gdynia, Sopot, Gdańsk
Próbki: {result['dataset']['samples']}

## Etykiety słabe

To nie jest pełny ground truth ekspercki.
Etykiety są regułowe i jawne:

- brak pomiaru PM10 jako anomalia jakości,
- wysoki PM10 Słupska przy niskiej medianie sąsiadów jako anomalia izolowana,
- wysoki PM10 Słupska przy wysokiej medianie sąsiadów jako epizod regionalny,
- pozostałe pomiary jako brak anomalii,
- brak sąsiadów jako UNKNOWN w L1+L2.

## Scenariusze

{scenarios}

## Wyniki

| Wariant | TP | FP | TN | FN | UNKNOWN | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 | {l1['tp']} | {l1['fp']} | {l1['tn']} | {l1['fn']} | {l1['unknown']} | {l1['precision']:.3f} | {l1['recall']:.3f} | {l1['f1']:.3f} | {l1['fpr']:.3f} |
| L1+L2 | {l2['tp']} | {l2['fp']} | {l2['tn']} | {l2['fn']} | {l2['unknown']} | {l2['precision']:.3f} | {l2['recall']:.3f} | {l2['f1']:.3f} | {l2['fpr']:.3f} |

Bootstrap F1 95% CI:
- L1: {b1['ci95_low']:.3f}–{b1['ci95_high']:.3f}, średnia {b1['mean']:.3f}
- L1+L2: {b2['ci95_low']:.3f}–{b2['ci95_high']:.3f}, średnia {b2['mean']:.3f}

## Ograniczenia

- Dane są rzeczywiste, ale etykiety są słabe i regułowe.
- Krótki okres obserwacji nie zastępuje zbioru walidacyjnego.
- Do pracy magisterskiej potrzebny jest dłuższy okres,
  niezależne etykietowanie incydentów i podział bez wycieku.
- Wynik pokazuje zachowanie reguł L1 i L1+L2,
  a nie ostateczną skuteczność produkcyjną.
"""
    Path(path).write_text(text, encoding="utf-8")
    return result


if __name__ == "__main__":
    result = write_report()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("Raport zapisany: EVALUATION_REAL_GIOS.md")
