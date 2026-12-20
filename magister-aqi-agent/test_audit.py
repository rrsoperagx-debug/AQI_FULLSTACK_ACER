import copy

import pytest

from audit import add_integrity, build_audit_event, verify_integrity
from producer import make_event


def test_producer_event_has_valid_payload_hash():
    event = make_event()
    assert len(event["integrity"]["payload_sha256"]) == 64
    verify_integrity(event)


def test_tampered_payload_fails_integrity_check():
    event = make_event()
    tampered = copy.deepcopy(event)
    tampered["payload"]["pm10_ug_m3"] = 0
    with pytest.raises(ValueError, match="SHA-256"):
        verify_integrity(tampered)


def test_audit_event_links_previous_hash():
    event = make_event()
    first = build_audit_event(
        event,
        action="INGEST_RECEIVED",
        actor_id="magister-aqi-agent",
        previous_hash=None,
    )
    second = build_audit_event(
        event,
        action="HITL_PAUSED",
        actor_id="magister-aqi-agent",
        previous_hash=first["payload"]["record_hash"],
    )
    assert first["payload"]["record_hash"]
    assert second["payload"]["previous_hash"] == first["payload"]["record_hash"]
    verify_integrity(first)
    verify_integrity(second)


def test_add_integrity_does_not_mutate_original_event():
    event = make_event()
    original = copy.deepcopy(event)
    signed = add_integrity(event, signer_id="test-signer")
    assert event == original
    assert signed["integrity"]["signer_id"] == "test-signer"
