from decision import build_hitl_decision_event
from schemas import validate_event
from worm import WormStore


def test_hitl_decision_event_matches_schema():
    state = {
        "event_id": "25ec0cb2-e64e-42b5-8bd7-baacd6074514",
        "correlation_id": "74827a79-dc7c-4333-a6f0-84472b839119",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "detected_at": "2026-12-19T12:11:12+00:00",
    }
    event = build_hitl_decision_event(
        state,
        case_id=state["event_id"],
        decision="ESCALATE",
        operator_id="rafal",
        note="Sprawdzić stację.",
    )
    validate_event(event)
    assert event["payload"]["decision"] == "ESCALATE"
    assert event["payload"]["hitl_response_ms"] >= 0


def test_hitl_decision_is_appended_to_worm_chain(tmp_path):
    state = {
        "event_id": "25ec0cb2-e64e-42b5-8bd7-baacd6074514",
        "correlation_id": "74827a79-dc7c-4333-a6f0-84472b839119",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "detected_at": "2026-12-19T12:11:12+00:00",
    }
    decision_event = build_hitl_decision_event(
        state,
        case_id=state["event_id"],
        decision="ESCALATE",
        operator_id="rafal",
        note="Sprawdzić stację.",
    )
    store = WormStore(str(tmp_path / "audit-worm.jsonl"))
    first = store.append(
        decision_event,
        action="HITL_PAUSED",
        actor_id="magister-aqi-agent",
    )
    second = store.append(
        decision_event,
        action="HITL_DECISION_ESCALATE",
        actor_id="rafal",
    )
    assert store.verify() == 2
    assert second["payload"]["previous_hash"] == first["payload"]["record_hash"]
    assert second["payload"]["action"] == "HITL_DECISION_ESCALATE"
