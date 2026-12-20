from evaluation import Sample, classify_l1, classify_l1_l2, metrics
from real_evaluation import bootstrap_f1, measurements_by_time


def test_measurements_by_time_preserves_null():
    data = [
        {"Data": "2026-12-19 17:00:00", "Wartość": None},
        {"Data": "2026-12-19 16:00:00", "Wartość": 24.5},
    ]
    assert measurements_by_time(data)["2026-12-19 17:00:00"] is None
    assert measurements_by_time(data)["2026-12-19 16:00:00"] == 24.5


def test_bootstrap_f1_returns_interval():
    samples = [
        Sample(90.0, 20.0, "OK", True, "real_isolated_high_pm10"),
        Sample(90.0, 85.0, "OK", False, "real_regional_high_pm10"),
        Sample(20.0, 20.0, "OK", False, "real_normal"),
        Sample(None, 20.0, "OK", True, "real_missing_measurement"),
    ]
    result = bootstrap_f1(samples, classify_l1_l2, rounds=100)
    assert 0.0 <= result["ci95_low"] <= result["ci95_high"] <= 1.0


def test_real_weak_label_metrics_separate_l1_and_l2():
    samples = [
        Sample(90.0, 85.0, "OK", False, "real_regional_high_pm10"),
        Sample(90.0, 20.0, "OK", True, "real_isolated_high_pm10"),
    ]
    assert metrics(samples, classify_l1)["fp"] == 1
    assert metrics(samples, classify_l1_l2)["fp"] == 0
