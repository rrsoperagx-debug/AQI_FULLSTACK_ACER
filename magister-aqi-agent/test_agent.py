from agent import graph


def run_case(pm10, neighbour_status, neighbour_median=None):
    return graph.invoke(
        {
            "station_id": "TEST-001",
            "pm10_ug_m3": pm10,
            "neighbour_status": neighbour_status,
            "neighbour_median_pm10_ug_m3": neighbour_median,
            "classification": "",
        }
    )["classification"]


def test_missing_pm10_is_not_zero():
    assert run_case(None, "OK") == "MISSING_MEASUREMENT"


def test_no_neighbours_forces_unknown():
    assert run_case(42.0, "UNKNOWN") == "UNKNOWN"


def test_anomaly_is_not_automatically_attack():
    assert run_case(42.0, "OK", 23.0) == "STATISTICAL_CHECK_REQUIRED"


def test_normal_measurement_is_valid():
    assert run_case(24.0, "OK", 23.0) == "VALID"


def test_regional_high_pm10_is_valid():
    assert run_case(90.0, "OK", 85.0) == "VALID"
