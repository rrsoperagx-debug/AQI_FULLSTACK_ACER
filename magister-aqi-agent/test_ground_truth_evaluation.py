from ground_truth_evaluation import (
    build_ground_truth_records,
    evaluate_ground_truth,
    temporal_split,
)


def station_series():
    return {
        "A": {
            f"2026-12-21 {hour:02d}:00:00": 20.0 + hour
            for hour in range(24)
        },
        "B": {
            f"2026-12-21 {hour:02d}:00:00": 21.0 + hour
            for hour in range(24)
        },
        "C": {
            f"2026-12-21 {hour:02d}:00:00": 22.0 + hour
            for hour in range(24)
        },
    }


def test_ground_truth_labels_come_from_injection_manifest():
    records = build_ground_truth_records(station_series(), seed=42)

    assert len(records) == 72
    assert {record.injection for record in records} == {
        "control",
        "regional_high_pm10",
        "isolated_spike",
        "subtle_drift",
        "missing_measurement",
        "unknown_neighbours",
    }
    assert all(len(record.manifest_sha256) == 64 for record in records)
    assert all(
        record.sample.is_anomaly
        == (
            record.injection
            in {
                "isolated_spike",
                "subtle_drift",
                "missing_measurement",
                "unknown_neighbours",
            }
        )
        for record in records
    )


def test_temporal_split_has_no_time_overlap():
    records = build_ground_truth_records(station_series(), seed=42)
    calibration, test = temporal_split(records)

    assert calibration[-1].measured_at < test[0].measured_at
    assert len(calibration) + len(test) == len(records)


def test_evaluation_reports_coverage_and_calibrated_threshold():
    records = build_ground_truth_records(station_series(), seed=42)
    result = evaluate_ground_truth(records)

    assert result["dataset"]["kind"].endswith("ground_truth")
    assert result["dataset"]["test_records"] == 36
    assert 35 <= result["dataset"]["calibrated_threshold_pm10_ug_m3"] <= 85
    assert result["test_metrics"]["l1_l2_fixed_50"]["coverage"] < 1.0
    assert result["test_metrics"]["l1_l2_fixed_50"]["unknown"] > 0


def test_drift_sensitivity_uses_fixed_deviation_threshold():
    from ground_truth_evaluation import evaluate_drift_sensitivity

    result = evaluate_drift_sensitivity(
        station_series(),
        magnitudes=(5.0, 15.0, 30.0),
        deviation_threshold=15.0,
    )

    assert result["deviation_threshold_pm10_ug_m3"] == 15.0
    assert set(result["magnitudes"]) == {"5", "15", "30"}
    assert (
        result["magnitudes"]["30"]["l1_l2_deviation"]["recall"]
        >= result["magnitudes"]["5"]["l1_l2_deviation"]["recall"]
    )
