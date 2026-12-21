import json
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Sample:
    pm10_ug_m3: float | None
    neighbour_pm10_ug_m3: float | None
    neighbour_status: str
    is_anomaly: bool
    scenario: str


def generate_dataset(seed: int = 42, per_scenario: int = 100) -> list[Sample]:
    """Generuje jawnie syntetyczny zbiór z ground truth."""
    rng = random.Random(seed)
    samples: list[Sample] = []

    for _ in range(per_scenario):
        samples.append(Sample(
            pm10_ug_m3=rng.uniform(5, 45),
            neighbour_pm10_ug_m3=rng.uniform(5, 45),
            neighbour_status="OK",
            is_anomaly=False,
            scenario="normal",
        ))
        samples.append(Sample(
            pm10_ug_m3=rng.uniform(55, 120),
            neighbour_pm10_ug_m3=rng.uniform(50, 115),
            neighbour_status="OK",
            is_anomaly=False,
            scenario="regional_high_pm10",
        ))
        samples.append(Sample(
            pm10_ug_m3=rng.uniform(120, 300),
            neighbour_pm10_ug_m3=rng.uniform(5, 45),
            neighbour_status="OK",
            is_anomaly=True,
            scenario="isolated_spike",
        ))
        samples.append(Sample(
            pm10_ug_m3=None,
            neighbour_pm10_ug_m3=rng.uniform(5, 45),
            neighbour_status="OK",
            is_anomaly=True,
            scenario="missing_measurement",
        ))
        samples.append(Sample(
            pm10_ug_m3=rng.uniform(55, 120),
            neighbour_pm10_ug_m3=None,
            neighbour_status="UNKNOWN",
            is_anomaly=False,
            scenario="unknown_neighbours",
        ))

    rng.shuffle(samples)
    return samples


def classify_l1(sample: Sample, threshold: float = 50.0) -> str:
    """L1: walidacja i próg bez korelacji sąsiedzkiej."""
    if sample.pm10_ug_m3 is None:
        return "MISSING_MEASUREMENT"
    if sample.pm10_ug_m3 < 0:
        return "INVALID_MEASUREMENT"
    if sample.pm10_ug_m3 > threshold:
        return "STATISTICAL_ANOMALY"
    return "VALID"


def classify_l1_l2(sample: Sample, threshold: float = 50.0) -> str:
    """L1+L2: próg i korelacja sąsiedzka, bez automatycznego ataku."""
    l1 = classify_l1(sample, threshold=threshold)
    if l1 in {"MISSING_MEASUREMENT", "INVALID_MEASUREMENT", "VALID"}:
        return l1
    if sample.neighbour_status == "UNKNOWN" or sample.neighbour_pm10_ug_m3 is None:
        return "UNKNOWN"
    if sample.neighbour_pm10_ug_m3 > threshold:
        return "VALID"
    return "STATISTICAL_ANOMALY"


def is_positive(classification: str) -> bool:
    return classification in {
        "MISSING_MEASUREMENT",
        "INVALID_MEASUREMENT",
        "STATISTICAL_ANOMALY",
    }


def metrics(samples: list[Sample], classifier) -> dict:
    tp = fp = tn = fn = unknown = 0
    for sample in samples:
        classification = classifier(sample)
        if classification == "UNKNOWN":
            unknown += 1
            continue
        predicted = is_positive(classification)
        if predicted and sample.is_anomaly:
            tp += 1
        elif predicted and not sample.is_anomaly:
            fp += 1
        elif not predicted and not sample.is_anomaly:
            tn += 1
        else:
            fn += 1

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "unknown": unknown,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr": fpr,
    }


def evaluate(seed: int = 42, per_scenario: int = 100) -> dict:
    samples = generate_dataset(seed=seed, per_scenario=per_scenario)
    return {
        "dataset": {
            "kind": "synthetic",
            "seed": seed,
            "samples": len(samples),
            "per_scenario": per_scenario,
            "scenarios": sorted({sample.scenario for sample in samples}),
        },
        "l1": metrics(samples, classify_l1),
        "l1_l2": metrics(samples, classify_l1_l2),
    }


def write_report(path: str = "EVALUATION_L1_L2.md") -> dict:
    result = evaluate()
    l1 = result["l1"]
    l2 = result["l1_l2"]
    text = f"""# Ewaluacja L1 oraz L1+L2

Data: 19 grudnia 2026
Zbiór: syntetyczny, seed 42, {result['dataset']['samples']} próbek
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
| L1 | {l1['tp']} | {l1['fp']} | {l1['tn']} | {l1['fn']} | {l1['unknown']} | {l1['precision']:.3f} | {l1['recall']:.3f} | {l1['f1']:.3f} | {l1['fpr']:.3f} |
| L1+L2 | {l2['tp']} | {l2['fp']} | {l2['tn']} | {l2['fn']} | {l2['unknown']} | {l2['precision']:.3f} | {l2['recall']:.3f} | {l2['f1']:.3f} | {l2['fpr']:.3f} |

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
"""
    Path(path).write_text(text, encoding="utf-8")
    return result


if __name__ == "__main__":
    result = write_report()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("Raport zapisany: EVALUATION_L1_L2.md")


def classify_l1_l2_deviation(
    sample: Sample,
    threshold: float = 50.0,
    deviation_threshold: float = 15.0,
) -> str:
    """L1+L2 z odchyleniem PM10 względem mediany sąsiadów."""
    if sample.pm10_ug_m3 is None:
        return "MISSING_MEASUREMENT"
    if sample.pm10_ug_m3 < 0:
        return "INVALID_MEASUREMENT"
    if sample.neighbour_status == "UNKNOWN" or sample.neighbour_pm10_ug_m3 is None:
        return "UNKNOWN"

    deviation = sample.pm10_ug_m3 - sample.neighbour_pm10_ug_m3
    if deviation >= deviation_threshold:
        return "STATISTICAL_ANOMALY"
    if sample.pm10_ug_m3 > threshold and sample.neighbour_pm10_ug_m3 <= threshold:
        return "STATISTICAL_ANOMALY"
    return "VALID"
