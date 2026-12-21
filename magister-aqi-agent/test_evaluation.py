from evaluation import (
    Sample,
    classify_l1,
    classify_l1_l2,
    evaluate,
    generate_dataset,
)


def test_dataset_is_synthetic_and_balanced_by_scenario():
    samples = generate_dataset(seed=42, per_scenario=10)
    assert len(samples) == 50
    assert {sample.scenario for sample in samples} == {
        "normal",
        "regional_high_pm10",
        "isolated_spike",
        "missing_measurement",
        "unknown_neighbours",
    }


def test_l2_reduces_false_positive_for_regional_high_pm10():
    sample = Sample(
        pm10_ug_m3=90.0,
        neighbour_pm10_ug_m3=85.0,
        neighbour_status="OK",
        is_anomaly=False,
        scenario="regional_high_pm10",
    )
    assert classify_l1(sample) == "STATISTICAL_ANOMALY"
    assert classify_l1_l2(sample) == "VALID"


def test_unknown_neighbours_are_not_classified_as_attack():
    sample = Sample(
        pm10_ug_m3=90.0,
        neighbour_pm10_ug_m3=None,
        neighbour_status="UNKNOWN",
        is_anomaly=False,
        scenario="unknown_neighbours",
    )
    assert classify_l1_l2(sample) == "UNKNOWN"


def test_evaluation_reports_l1_and_l1_l2_metrics():
    result = evaluate(seed=42, per_scenario=100)
    assert result["dataset"]["kind"] == "synthetic"
    assert result["dataset"]["samples"] == 500
    assert result["l1_l2"]["precision"] > result["l1"]["precision"]
    assert result["l1_l2"]["fpr"] < result["l1"]["fpr"]
    assert result["l1_l2"]["unknown"] == 100


def test_deviation_detects_subtle_drift_below_absolute_threshold():
    from evaluation import classify_l1_l2_deviation

    sample = Sample(
        pm10_ug_m3=38.0,
        neighbour_pm10_ug_m3=23.0,
        neighbour_status="OK",
        is_anomaly=True,
        scenario="subtle_drift",
    )
    assert classify_l1_l2(sample) == "VALID"
    assert (
        classify_l1_l2_deviation(sample, deviation_threshold=15.0)
        == "STATISTICAL_ANOMALY"
    )


def test_deviation_preserves_missing_and_unknown_invariants():
    from evaluation import classify_l1_l2_deviation

    missing = Sample(None, 23.0, "OK", True, "missing_measurement")
    unknown = Sample(90.0, None, "UNKNOWN", True, "unknown_neighbours")
    assert classify_l1_l2_deviation(missing) == "MISSING_MEASUREMENT"
    assert classify_l1_l2_deviation(unknown) == "UNKNOWN"
