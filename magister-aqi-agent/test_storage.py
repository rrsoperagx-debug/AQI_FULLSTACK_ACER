from publication import build_publication_event
from storage import publication_row


def approved_state():
    return {
        "event_id": "b69a33b8-5576-4ce9-81fe-5eff99a9292e",
        "correlation_id": "ede6070e-55fe-4f7d-a7c9-e28b99be0ddc",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "pm10_ug_m3": 42.5,
        "neighbour_status": "OK",
        "classification": "STATISTICAL_CHECK_REQUIRED",
        "hitl_decision": "APPROVE",
    }


def test_publication_row_contains_measurement_and_hash():
    event = build_publication_event(
        approved_state(),
        case_id="b69a33b8-5576-4ce9-81fe-5eff99a9292e",
        approved_by="rafal",
    )
    row = publication_row(event)
    assert row["station_id"] == "SLUPSK-001"
    assert row["pm10_ug_m3"] == 42.5
    assert len(row["payload_sha256"]) == 64
