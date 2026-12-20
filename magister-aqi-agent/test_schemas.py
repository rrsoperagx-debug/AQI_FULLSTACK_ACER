import copy
import uuid
from datetime import UTC, datetime

import pytest

from schemas import validate_event


def make_event(event_type, payload):
    now = datetime.now(UTC).isoformat()
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": event_type,
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": str(uuid.uuid4()),
        "causation_id": None,
        "source_id": "simulator-001",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "payload": payload,
    }


def test_ingest_raw_allows_null_pm10_and_unknown_neighbours():
    event = make_event(
        "aqi.ingest.raw",
        {
            "pm10_ug_m3": None,
            "neighbour_status": "UNKNOWN",
            "is_simulation": True,
        },
    )
    validate_event(event)


def test_simulation_flag_must_match_envelope_and_payload():
    event = make_event(
        "aqi.ingest.raw",
        {
            "pm10_ug_m3": None,
            "neighbour_status": "UNKNOWN",
            "is_simulation": False,
        },
    )
    with pytest.raises(ValueError, match="is_simulation"):
        validate_event(event)


def test_detection_rejects_attack_as_automatic_classification():
    event = make_event(
        "aqi.detection.events",
        {
            "classification": "ATTACK",
            "detected_at": datetime.now(UTC).isoformat(),
            "detection_delay_ms": 12,
            "is_simulation": True,
        },
    )
    with pytest.raises(ValueError):
        validate_event(event)


def test_hitl_decision_has_separate_response_time():
    event = make_event(
        "aqi.hitl.decisions",
        {
            "case_id": "aqi-case-slupsk-001",
            "decision": "ESCALATE",
            "operator_id": "rafal",
            "hitl_decided_at": datetime.now(UTC).isoformat(),
            "hitl_response_ms": 60000,
            "is_simulation": True,
            "note": "Sprawdzić stację.",
        },
    )
    validate_event(event)


def test_envelope_rejects_unknown_fields():
    event = make_event(
        "aqi.ingest.raw",
        {
            "pm10_ug_m3": 42.5,
            "neighbour_status": "OK",
            "is_simulation": True,
        },
    )
    broken = copy.deepcopy(event)
    broken["unexpected"] = "field"
    with pytest.raises(ValueError):
        validate_event(broken)
