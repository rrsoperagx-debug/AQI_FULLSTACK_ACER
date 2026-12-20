import uuid
from datetime import UTC, datetime
from typing import Any

from audit import add_integrity
from schemas import validate_event


def build_hitl_decision_event(
    state: dict[str, Any],
    *,
    case_id: str,
    decision: str,
    operator_id: str,
    note: str = "",
) -> dict[str, Any]:
    """Buduje zdarzenie decyzji HitL zgodne z kontraktami schemas/v1."""
    now = datetime.now(UTC)
    detected_at_raw = state.get("detected_at")
    if detected_at_raw:
        detected_at = datetime.fromisoformat(detected_at_raw)
        hitl_response_ms = max(0.0, (now - detected_at).total_seconds() * 1000)
    else:
        hitl_response_ms = 0.0

    is_simulation = bool(state.get("is_simulation", True))
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.hitl.decisions",
        "schema_version": "v1",
        "occurred_at": now.isoformat(),
        "ingested_at": now.isoformat(),
        "correlation_id": state.get("correlation_id") or str(uuid.uuid4()),
        "causation_id": state.get("event_id") or case_id,
        "source_id": "magister-aqi-agent",
        "station_id": state.get("station_id") or "UNKNOWN",
        "city": state.get("city") or "UNKNOWN",
        "is_simulation": is_simulation,
        "payload": {
            "case_id": case_id,
            "decision": decision,
            "operator_id": operator_id,
            "hitl_decided_at": now.isoformat(),
            "hitl_response_ms": hitl_response_ms,
            "is_simulation": is_simulation,
            "note": note or None,
        },
    }
    event = add_integrity(event, signer_id=operator_id)
    validate_event(event)
    return event


def publish_hitl_decision(producer, decision_event: dict[str, Any]) -> None:
    """Publikuje decyzję HitL na topic aqi.hitl.decisions.v1."""
    validate_event(decision_event)
    delivery = {"error": None}

    def delivery_report(err, msg):
        delivery["error"] = err
        if err is None:
            print(
                f"Decyzja HitL opublikowana: topic={msg.topic()} "
                f"partition={msg.partition()} offset={msg.offset()}"
            )

    producer.produce(
        "aqi.hitl.decisions.v1",
        key=decision_event["payload"]["case_id"].encode("utf-8"),
        value=__import__("json").dumps(decision_event, ensure_ascii=False).encode("utf-8"),
        callback=delivery_report,
    )
    remaining = producer.flush(10)
    if remaining:
        raise RuntimeError("Nie udało się opublikować decyzji HitL do Kafki")
    if delivery["error"] is not None:
        raise RuntimeError(f"Błąd publikacji decyzji HitL: {delivery['error']}")
