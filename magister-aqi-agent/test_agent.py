from agent import graph


def run_case(pm10, neighbour_status):
    return graph.invoke(
        {
            "station_id": "TEST-001",
            "pm10_ug_m3": pm10,
            "neighbour_status": neighbour_status,
            "classification": "",
        }
    )["classification"]


def test_missing_pm10_is_not_zero():
    assert run_case(None, "OK") == "MISSING_MEASUREMENT"


def test_no_neighbours_forces_unknown():
    assert run_case(42.0, "UNKNOWN") == "UNKNOWN"


def test_anomaly_is_not_automatically_attack():
    assert run_case(42.0, "OK") == "STATISTICAL_CHECK_REQUIRED"
