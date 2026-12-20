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