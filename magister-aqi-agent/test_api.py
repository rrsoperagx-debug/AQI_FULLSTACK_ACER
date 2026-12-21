from fastapi.testclient import TestClient

from api import app


client = TestClient(app)


def preview_payload(**overrides):
    payload = {
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "pm10_ug_m3": 42.5,
        "neighbour_count": 2,
        "is_simulation": True,
    }
    payload.update(overrides)
    return payload


def test_health_reports_api_process_without_claiming_dependency_readiness():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "magister-aqi-agent-api",
        "classification": "deterministic",
    }


def test_cors_allows_loopback_angular_origins():
    response = client.options(
        "/api/v1/detections/preview",
        headers={
            "Origin": "http://127.0.0.1:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3000"


def test_preview_preserves_null_pm10_and_marks_simulation():
    response = client.post(
        "/api/v1/detections/preview",
        json=preview_payload(pm10_ug_m3=None, neighbour_count=0),
    )

    assert response.status_code == 200
    assert response.json()["pm10_ug_m3"] is None
    assert response.json()["classification"] == "MISSING_MEASUREMENT"
    assert response.json()["neighbour_status"] == "UNKNOWN"
    assert response.json()["is_simulation"] is True
    assert response.json()["preview_only"] is True


def test_preview_zero_is_a_measurement_and_too_few_neighbours_is_unknown():
    response = client.post(
        "/api/v1/detections/preview",
        json=preview_payload(pm10_ug_m3=0, neighbour_count=1),
    )

    assert response.status_code == 200
    assert response.json()["pm10_ug_m3"] == 0
    assert response.json()["classification"] == "UNKNOWN"
    assert response.json()["neighbour_status"] == "UNKNOWN"


def test_preview_with_two_neighbours_requires_statistical_check_not_attack():
    response = client.post(
        "/api/v1/detections/preview",
        json=preview_payload(neighbour_count=2),
    )

    assert response.status_code == 200
    assert response.json()["classification"] == "STATISTICAL_CHECK_REQUIRED"
    assert response.json()["classification"] != "ATTACK"
    assert response.json()["neighbour_status"] == "OK"


def test_preview_rejects_real_data_and_unexpected_fields():
    real_data_response = client.post(
        "/api/v1/detections/preview",
        json=preview_payload(is_simulation=False),
    )
    unexpected_field_response = client.post(
        "/api/v1/detections/preview",
        json=preview_payload(untrusted="ignored fields are not allowed"),
    )

    assert real_data_response.status_code == 422
    assert unexpected_field_response.status_code == 422

def test_latest_measurement_returns_real_gios_pm10_with_neighbours(monkeypatch):
    import api

    monkeypatch.setattr(
        api,
        "fetch_measurements",
        lambda: [{"Data": "2026-12-19 16:00:00", "Wartość": 24.5}],
    )
    monkeypatch.setattr(
        api,
        "fetch_neighbour_measurements",
        lambda: {
            "PmGdyPorebsk": [{"Data": "2026-12-19 16:00:00", "Wartość": 30.0}],
            "PmSopBiPlowc": [{"Data": "2026-12-19 16:00:00", "Wartość": 28.0}],
            "PmGdaWyzwole": [{"Data": "2026-12-19 16:00:00", "Wartość": None}],
        },
    )

    response = client.get("/api/v1/measurements/latest")

    assert response.status_code == 200
    body = response.json()
    assert body["station_id"] == "PmSlupKniazi"
    assert body["source"] == "GIOŚ"
    assert body["parameter"] == "PM10"
    assert body["unit"] == "µg/m³"
    assert body["averaging_period"] == "1h"
    assert body["measured_at"] == "2026-12-19T15:00:00+00:00"
    assert body["pm10_ug_m3"] == 24.5
    assert body["neighbour_status"] == "OK"
    assert body["neighbour_count"] == 2
    assert body["neighbour_median_pm10_ug_m3"] == 29.0
    assert body["classification"] == "VALID"
    assert body["is_simulation"] is False
    assert body["read_only"] is True


def test_latest_measurement_preserves_null_and_unknown_neighbours(monkeypatch):
    import api

    monkeypatch.setattr(
        api,
        "fetch_measurements",
        lambda: [{"Data": "2026-12-19 17:00:00", "Wartość": None}],
    )
    monkeypatch.setattr(api, "fetch_neighbour_measurements", lambda: {})

    response = client.get("/api/v1/measurements/latest")

    assert response.status_code == 200
    body = response.json()
    assert body["pm10_ug_m3"] is None
    assert body["neighbour_status"] == "UNKNOWN"
    assert body["neighbour_count"] == 0
    assert body["neighbour_median_pm10_ug_m3"] is None
    assert body["classification"] == "MISSING_MEASUREMENT"


def test_latest_measurement_reports_gios_failure_as_502(monkeypatch):
    import api

    def fail():
        raise RuntimeError("upstream unavailable")

    monkeypatch.setattr(api, "fetch_measurements", fail)

    response = client.get("/api/v1/measurements/latest")

    assert response.status_code == 502


def test_stations_returns_pm10_registry_and_coverage_gaps():
    response = client.get("/api/v1/stations")

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "GIOŚ"
    assert body["parameter"] == "PM10"
    assert len(body["stations"]) == 8
    assert {station["city"] for station in body["stations"]} == {
        "Gdańsk",
        "Gdynia",
        "Sopot",
        "Słupsk",
    }
    assert body["coverage_gaps"][0]["city"] == "Ustka"
    assert body["coverage_gaps"][1]["station_id"] == "PmGdaPowWiel"
    assert body["read_only"] is True


def test_latest_measurements_all_preserves_null_and_correlates_neighbours(monkeypatch):
    import api

    values_by_sensor = {
        26171: 23.7,
        31623: 22.0,
        4761: 23.1,
        4681: 24.0,
        4706: 22.7,
        4715: 23.0,
        26219: 22.3,
        16071: None,
    }

    def fake_fetch_measurements(sensor_id=16071, size=20):
        return [
            {
                "Data": "2026-12-21 10:00:00",
                "Wartość": values_by_sensor[sensor_id],
            }
        ]

    monkeypatch.setattr(api, "fetch_measurements", fake_fetch_measurements)

    response = client.get("/api/v1/measurements/latest/all")

    assert response.status_code == 200
    body = response.json()
    assert len(body["stations"]) == 8
    slupsk = next(
        station for station in body["stations"]
        if station["station_id"] == "PmSlupKniazi"
    )
    assert slupsk["data_status"] == "MISSING"
    assert slupsk["pm10_ug_m3"] is None
    assert slupsk["neighbour_status"] == "OK"
    assert slupsk["neighbour_count"] == 7
    assert slupsk["classification"] == "MISSING_MEASUREMENT"
    assert body["is_simulation"] is False
    assert body["read_only"] is True


def test_latest_measurements_all_reports_station_error_without_failing_all(monkeypatch):
    import api

    def fake_fetch_measurements(sensor_id=16071, size=20):
        if sensor_id == 16071:
            raise RuntimeError("upstream unavailable")
        return [{"Data": "2026-12-21 10:00:00", "Wartość": 20.0}]

    monkeypatch.setattr(api, "fetch_measurements", fake_fetch_measurements)

    response = client.get("/api/v1/measurements/latest/all")

    assert response.status_code == 200
    slupsk = next(
        station for station in response.json()["stations"]
        if station["station_id"] == "PmSlupKniazi"
    )
    assert slupsk["data_status"] == "ERROR"
    assert slupsk["classification"] is None
    assert slupsk["error"]


def test_latest_measurements_all_aligns_async_publication_to_common_slot(monkeypatch):
    import api

    def fake_fetch_measurements(sensor_id=16071, size=20):
        if sensor_id == 26171:
            return [
                {"Data": "2026-12-21 11:00:00", "Wartość": 23.1},
                {"Data": "2026-12-21 10:00:00", "Wartość": 23.7},
            ]
        return [
            {"Data": "2026-12-21 11:00:00", "Wartość": None},
            {"Data": "2026-12-21 10:00:00", "Wartość": 22.0},
        ]

    monkeypatch.setattr(api, "fetch_measurements", fake_fetch_measurements)

    response = client.get("/api/v1/measurements/latest/all")

    assert response.status_code == 200
    body = response.json()
    assert body["common_measured_at"] == "2026-12-21T09:00:00+00:00"
    assert {
        station["measured_at"] for station in body["stations"]
    } == {"2026-12-21T09:00:00+00:00"}
    assert all(
        station["data_status"] == "AVAILABLE"
        for station in body["stations"]
    )
    assert all(
        station["neighbour_status"] == "OK"
        for station in body["stations"]
    )


def test_latest_measurements_all_aligns_async_publication_to_common_slot(monkeypatch):
    import api

    def fake_fetch_measurements(sensor_id=16071, size=20):
        if sensor_id == 26171:
            return [
                {"Data": "2026-12-21 11:00:00", "Wartość": 23.1},
                {"Data": "2026-12-21 10:00:00", "Wartość": 23.7},
            ]
        return [
            {"Data": "2026-12-21 11:00:00", "Wartość": None},
            {"Data": "2026-12-21 10:00:00", "Wartość": 22.0},
        ]

    monkeypatch.setattr(api, "fetch_measurements", fake_fetch_measurements)

    response = client.get("/api/v1/measurements/latest/all")

    assert response.status_code == 200
    body = response.json()
    assert body["common_measured_at"] == "2026-12-21T09:00:00+00:00"
    assert {
        station["measured_at"] for station in body["stations"]
    } == {"2026-12-21T09:00:00+00:00"}
    assert all(
        station["data_status"] == "AVAILABLE"
        for station in body["stations"]
    )
    assert all(
        station["neighbour_status"] == "OK"
        for station in body["stations"]
    )
