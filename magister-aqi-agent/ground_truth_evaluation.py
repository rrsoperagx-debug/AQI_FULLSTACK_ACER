"""Ewaluacja z kontrolowanym ground truth na rzeczywistym baseline GIOŚ.

Etykieta pochodzi wyłącznie z manifestu wstrzyknięcia. Klasyfikator nie widzi
scenariusza ani informacji, czy próbka została zmodyfikowana.
"""

from __future__ import annotations

import hashlib
import json
import random
import statistics
from dataclasses import dataclass
from pathlib import Path

from evaluation import (
    Sample,
    classify_l1,
    classify_l1_l2,
    classify_l1_l2_deviation,
    metrics,
)
from gios_adapter import PROJECT_PM10_STATIONS, fetch_measurements


SCENARIOS = (
    "control",
    "regional_high_pm10",
    "isolated_spike",
    "subtle_drift",
    "missing_measurement",
    "unknown_neighbours",
)

POSITIVE_SCENARIOS = {
    "isolated_spike",
    "subtle_drift",
    "missing_measurement",
    "unknown_neighbours",
}


@dataclass(frozen=True)
class GroundTruthRecord:
    station_id: str
    measured_at: str
    sample: Sample
    injection: str
    manifest_sha256: str


def _manifest_hash(station_id: str, measured_at: str, injection: str) -> str:
    payload = f"{station_id}|{measured_at}|{injection}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_ground_truth_records(
    station_series: dict[str, dict[str, float | None]],
    *,
    seed: int = 42,
    drift_magnitude: float = 15.0,
) -> list[GroundTruthRecord]:
    """Buduje rekordy z rzeczywistego baseline i kontrolowanych wstrzyknięć."""
    rng = random.Random(seed)
    baseline: list[tuple[str, str, float, float]] = []

    for station_id, series in station_series.items():
        for measured_at, pm10 in series.items():
            if pm10 is None:
                continue
            neighbour_values = [
                other_series[measured_at]
                for other_id, other_series in station_series.items()
                if other_id != station_id
                and other_series.get(measured_at) is not None
            ]
            if len(neighbour_values) < 2:
                continue
            baseline.append(
                (
                    station_id,
                    measured_at,
                    float(pm10),
                    float(statistics.median(neighbour_values)),
                )
            )

    baseline.sort(key=lambda item: (item[1], item[0]))
    assignments = [
        SCENARIOS[index % len(SCENARIOS)] for index in range(len(baseline))
    ]
    rng.shuffle(assignments)

    records: list[GroundTruthRecord] = []
    for (station_id, measured_at, pm10, neighbour_pm10), injection in zip(
        baseline, assignments, strict=True
    ):
        if injection == "control":
            sample_pm10 = pm10
            sample_neighbour = neighbour_pm10
            neighbour_status = "OK"
        elif injection == "regional_high_pm10":
            sample_pm10 = neighbour_pm10 + 60.0
            sample_neighbour = neighbour_pm10 + 55.0
            neighbour_status = "OK"
        elif injection == "isolated_spike":
            sample_pm10 = neighbour_pm10 + 80.0
            sample_neighbour = neighbour_pm10
            neighbour_status = "OK"
        elif injection == "subtle_drift":
            sample_pm10 = neighbour_pm10 + drift_magnitude
            sample_neighbour = neighbour_pm10
            neighbour_status = "OK"
        elif injection == "missing_measurement":
            sample_pm10 = None
            sample_neighbour = neighbour_pm10
            neighbour_status = "OK"
        elif injection == "unknown_neighbours":
            sample_pm10 = neighbour_pm10 + 80.0
            sample_neighbour = None
            neighbour_status = "UNKNOWN"
        else:  # pragma: no cover - SCENARIOS jest zamkniętą listą
            raise ValueError(f"Nieznany scenariusz: {injection}")

        records.append(
            GroundTruthRecord(
                station_id=station_id,
                measured_at=measured_at,
                sample=Sample(
                    pm10_ug_m3=sample_pm10,
                    neighbour_pm10_ug_m3=sample_neighbour,
                    neighbour_status=neighbour_status,
                    is_anomaly=injection in POSITIVE_SCENARIOS,
                    scenario=injection,
                ),
                injection=injection,
                manifest_sha256=_manifest_hash(
                    station_id,
                    measured_at,
                    f"{injection}:{drift_magnitude:g}",
                ),
            )
        )
    return records


def fetch_station_series(size: int = 168) -> dict[str, dict[str, float | None]]:
    """Pobiera rzeczywiste serie PM10 wszystkich stacji projektu."""
    series: dict[str, dict[str, float | None]] = {}
    for station in PROJECT_PM10_STATIONS:
        measurements = fetch_measurements(
            sensor_id=station["sensor_id"], size=size
        )
        series[station["station_id"]] = {
            item["Data"]: item.get("Wartość")
            for item in measurements
            if item.get("Data")
        }
    return series


def temporal_split(
    records: list[GroundTruthRecord],
) -> tuple[list[GroundTruthRecord], list[GroundTruthRecord]]:
    """Dzieli rekordy chronologicznie bez mieszania czasu."""
    ordered = sorted(records, key=lambda record: (record.measured_at, record.station_id))
    unique_times = sorted({record.measured_at for record in ordered})
    if len(unique_times) < 2:
        return ordered, []
    split_time = unique_times[len(unique_times) // 2]
    calibration = [
        record for record in ordered if record.measured_at < split_time
    ]
    test = [
        record for record in ordered if record.measured_at >= split_time
    ]
    return calibration, test


def metrics_with_coverage(samples: list[Sample], classifier) -> dict:
    result = metrics(samples, classifier)
    total = len(samples)
    classified = total - result["unknown"]
    result["total"] = total
    result["coverage"] = classified / total if total else 0.0
    result["unknown_rate"] = result["unknown"] / total if total else 0.0
    return result


def calibrate_threshold(records: list[GroundTruthRecord]) -> float:
    """Wybiera próg wyłącznie na części kalibracyjnej."""
    samples = [record.sample for record in records]
    candidates = [float(value) for value in range(35, 86, 5)]
    scored = [
        (
            metrics(samples, lambda sample, t=threshold: classify_l1_l2(sample, t))["f1"],
            -abs(threshold - 50.0),
            threshold,
        )
        for threshold in candidates
    ]
    return max(scored)[2]


def calibrate_deviation_threshold(
    records: list[GroundTruthRecord],
) -> float:
    """Wybiera próg odchylenia wyłącznie na części kalibracyjnej."""
    samples = [record.sample for record in records]
    candidates = [float(value) for value in range(5, 36, 5)]
    scored = [
        (
            metrics(
                samples,
                lambda sample, d=deviation: classify_l1_l2_deviation(
                    sample,
                    threshold=50.0,
                    deviation_threshold=d,
                ),
            )["f1"],
            -abs(deviation - 15.0),
            deviation,
        )
        for deviation in candidates
    ]
    return max(scored)[2]


def bootstrap_f1(
    records: list[GroundTruthRecord],
    classifier,
    *,
    seed: int = 42,
    rounds: int = 1000,
) -> dict:
    if not records:
        return {"mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    rng = random.Random(seed)
    samples = [record.sample for record in records]
    values = []
    for _ in range(rounds):
        bootstrap = [rng.choice(samples) for _ in samples]
        values.append(metrics(bootstrap, classifier)["f1"])
    values.sort()
    return {
        "mean": statistics.mean(values),
        "ci95_low": values[int(0.025 * rounds)],
        "ci95_high": values[int(0.975 * rounds) - 1],
    }


def evaluate_ground_truth(
    records: list[GroundTruthRecord],
) -> dict:
    calibration, test = temporal_split(records)
    calibrated_threshold = calibrate_threshold(calibration)
    calibrated_deviation = calibrate_deviation_threshold(calibration)
    test_samples = [record.sample for record in test]

    classifiers = {
        "l1_fixed_50": lambda sample: classify_l1(sample, threshold=50.0),
        "l1_l2_fixed_50": lambda sample: classify_l1_l2(sample, threshold=50.0),
        "l1_l2_calibrated": lambda sample: classify_l1_l2(
            sample, threshold=calibrated_threshold
        ),
        "l1_l2_deviation": lambda sample: classify_l1_l2_deviation(
            sample,
            threshold=50.0,
            deviation_threshold=calibrated_deviation,
        ),
    }
    scenarios: dict[str, int] = {}
    for record in records:
        scenarios[record.injection] = scenarios.get(record.injection, 0) + 1

    return {
        "dataset": {
            "kind": "real_gios_baseline_controlled_injection_ground_truth",
            "source": "GIOŚ pjp-api/v1",
            "stations": sorted({record.station_id for record in records}),
            "records": len(records),
            "calibration_records": len(calibration),
            "test_records": len(test),
            "calibration_period": [
                calibration[0].measured_at if calibration else None,
                calibration[-1].measured_at if calibration else None,
            ],
            "test_period": [
                test[0].measured_at if test else None,
                test[-1].measured_at if test else None,
            ],
            "scenarios": scenarios,
            "calibrated_threshold_pm10_ug_m3": calibrated_threshold,
            "calibrated_deviation_threshold_pm10_ug_m3": calibrated_deviation,
        },
        "test_metrics": {
            name: metrics_with_coverage(test_samples, classifier)
            for name, classifier in classifiers.items()
        },
        "bootstrap_f1": {
            name: bootstrap_f1(test, classifier)
            for name, classifier in classifiers.items()
        },
    }


def write_report(
    path: str = "EVALUATION_GROUND_TRUTH.md",
    *,
    size: int = 168,
) -> dict:
    records = build_ground_truth_records(fetch_station_series(size=size))
    result = evaluate_ground_truth(records)
    dataset = result["dataset"]

    rows = []
    labels = {
        "l1_fixed_50": "L1, próg 50",
        "l1_l2_fixed_50": "L1+L2, próg 50",
        "l1_l2_calibrated": "L1+L2, próg kalibrowany",
        "l1_l2_deviation": "L1+L2+odchylenie",
    }
    for key, label in labels.items():
        item = result["test_metrics"][key]
        bootstrap = result["bootstrap_f1"][key]
        rows.append(
            "| {label} | {tp} | {fp} | {tn} | {fn} | {unknown} | "
            "{precision:.3f} | {recall:.3f} | {f1:.3f} | {fpr:.3f} | "
            "{coverage:.3f} | {low:.3f}–{high:.3f} |".format(
                label=label,
                low=bootstrap["ci95_low"],
                high=bootstrap["ci95_high"],
                **item,
            )
        )

    scenarios = "\n".join(
        f"- {name}: {count}"
        for name, count in sorted(dataset["scenarios"].items())
    )
    text = f"""# Ewaluacja z kontrolowanym ground truth

Data: 21 grudnia 2026
Źródło baseline: oficjalne API GIOŚ pjp-api/v1
Stacje: {", ".join(dataset["stations"])}
Rekordy: {dataset["records"]}
Kalibracja: {dataset["calibration_records"]} rekordów,
{dataset["calibration_period"][0]} – {dataset["calibration_period"][1]}
Test: {dataset["test_records"]} rekordów,
{dataset["test_period"][0]} – {dataset["test_period"][1]}
Próg kalibrowany wyłącznie na części kalibracyjnej:
{dataset["calibrated_threshold_pm10_ug_m3"]:.0f} µg/m³
Próg odchylenia względem mediany sąsiadów kalibrowany wyłącznie
na części kalibracyjnej:
{dataset["calibrated_deviation_threshold_pm10_ug_m3"]:.0f} µg/m³

## Protokół ground truth

Etykieta pochodzi z manifestu kontrolowanego wstrzyknięcia do rzeczywistego
baseline PM10. Klasyfikator nie widzi scenariusza ani informacji o modyfikacji.
Podział jest chronologiczny, więc część testowa nie uczestniczy w kalibracji
progu. Każdy rekord ma skrót SHA-256 manifestu stacji, slotu i scenariusza.

Scenariusze:

{scenarios}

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
{chr(10).join(rows)}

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
"""
    Path(path).write_text(text, encoding="utf-8")
    return result


if __name__ == "__main__":
    result = write_report()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("Raport zapisany: EVALUATION_GROUND_TRUTH.md")


DRIFT_MAGNITUDES = (5.0, 10.0, 15.0, 20.0, 25.0, 30.0)


def evaluate_drift_sensitivity(
    station_series: dict[str, dict[str, float | None]],
    *,
    magnitudes: tuple[float, ...] = DRIFT_MAGNITUDES,
    deviation_threshold: float = 15.0,
) -> dict:
    """Ocenia stały próg odchylenia dla różnych magnitud dryfu."""
    results = {}
    for magnitude in magnitudes:
        records = build_ground_truth_records(
            station_series,
            drift_magnitude=magnitude,
        )
        _, test = temporal_split(records)
        test_samples = [record.sample for record in test]
        results[f"{magnitude:g}"] = {
            "magnitude_pm10_ug_m3": magnitude,
            "test_records": len(test),
            "l1_l2_fixed_50": metrics_with_coverage(
                test_samples,
                lambda sample: classify_l1_l2(sample, threshold=50.0),
            ),
            "l1_l2_deviation": metrics_with_coverage(
                test_samples,
                lambda sample: classify_l1_l2_deviation(
                    sample,
                    threshold=50.0,
                    deviation_threshold=deviation_threshold,
                ),
            ),
        }
    return {
        "deviation_threshold_pm10_ug_m3": deviation_threshold,
        "magnitudes": results,
    }


def write_drift_sensitivity_report(
    path: str = "EVALUATION_DRIFT_SENSITIVITY.md",
    *,
    size: int = 168,
) -> dict:
    result = evaluate_drift_sensitivity(fetch_station_series(size=size))
    rows = []
    for item in result["magnitudes"].values():
        baseline = item["l1_l2_fixed_50"]
        deviation = item["l1_l2_deviation"]
        rows.append(
            "| {magnitude:.0f} | {records} | {b_precision:.3f} | "
            "{b_recall:.3f} | {b_f1:.3f} | {b_fpr:.3f} | "
            "{d_precision:.3f} | {d_recall:.3f} | {d_f1:.3f} | "
            "{d_fpr:.3f} | {coverage:.3f} |".format(
                magnitude=item["magnitude_pm10_ug_m3"],
                records=item["test_records"],
                b_precision=baseline["precision"],
                b_recall=baseline["recall"],
                b_f1=baseline["f1"],
                b_fpr=baseline["fpr"],
                d_precision=deviation["precision"],
                d_recall=deviation["recall"],
                d_f1=deviation["f1"],
                d_fpr=deviation["fpr"],
                coverage=deviation["coverage"],
            )
        )

    text = f"""# Walidacja magnitud dryfu PM10

Data: 21 grudnia 2026
Źródło baseline: oficjalne API GIOŚ pjp-api/v1
Stały próg odchylenia względem mediany sąsiadów:
{result["deviation_threshold_pm10_ug_m3"]:.0f} µg/m³

## Protokół

Dla każdej magnitudy użyto tego samego rzeczywistego baseline 8 stacji,
tego samego manifestu wstrzyknięć i tego samego chronologicznego podziału
kalibracja/test. Próg odchylenia nie był kalibrowany osobno dla magnitudy.
Wyniki dotyczą wyłącznie części testowej.

## Wyniki

| Dryf µg/m³ | Test | L1+L2 Precision | L1+L2 Recall | L1+L2 F1 | L1+L2 FPR | Odchylenie Precision | Odchylenie Recall | Odchylenie F1 | Odchylenie FPR | Coverage |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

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
"""
    Path(path).write_text(text, encoding="utf-8")
    return result
