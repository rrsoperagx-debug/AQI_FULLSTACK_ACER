import json
import uuid
from datetime import UTC, datetime
from typing import Any

from audit import add_integrity
from schemas import validate_event


def build_publication_event(
    state: dict[str, Any],
    *,
    case_id: str,
    approved_by: str,
) -> dict[str, Any]:
    """Buduje zdarzenie zatwierdzonej publikacji danych AQI."""
    if state.get("hitl_decision") != "APPROVE":
        raise ValueError("Publikacja wymaga decyzji HitL APPROVE")
    pm10 = state.get("pm10_ug_m3")
    if pm10 is None:
        raise ValueError("Nie można opublikować braku pomiaru PM10 jako danych")
    if state.get("classification") == "MISSING_MEASUREMENT":
        raise ValueError("Nie można opublikować zdarzenia MISSING_MEASUREMENT")

    now = datetime.now(UTC).isoformat()
    is_simulation = bool(state.get("is_simulation", True))
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.publication.approved",
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": state.get("correlation_id") or str(uuid.uuid4()),
        "causation_id": state.get("event_id") or case_id,
        "source_id": "magister-aqi-agent",
        "station_id": state.get("station_id") or "UNKNOWN",
        "city": state.get("city") or "UNKNOWN",
        "is_simulation": is_simulation,
        "payload": {
            "case_id": case_id,
            "pm10_ug_m3": pm10,
            "neighbour_status": state.get("neighbour_status") or "UNKNOWN",
            "classification": state.get("classification") or "UNKNOWN",
            "approved_by": approved_by,
            "approved_at": now,
            "is_simulation": is_simulation,
        },
    }
    event = add_integrity(event, signer_id=approved_by)
    validate_event(event)
    return event


def publish_approved_data(producer, publication_event: dict[str, Any]) -> None:
    """Publikuje zatwierdzone dane na topic aqi.publication.approved.v1."""
    validate_event(publication_event)
    delivery = {"error": None}

    def delivery_report(err, msg):
        delivery["error"] = err
        if err is None:
            print(
                f"Zatwierdzone dane opublikowane: topic={msg.topic()} "
                f"partition={msg.partition()} offset={msg.offset()}"
            )

    producer.produce(
        "aqi.publication.approved.v1",
        key=publication_event["station_id"].encode("utf-8"),
        value=json.dumps(publication_event, ensure_ascii=False).encode("utf-8"),
        callback=delivery_report,
    )
    remaining = producer.flush(10)
    if remaining:
        raise RuntimeError("Nie udało się opublikować zatwierdzonych danych do Kafki")
    if delivery["error"] is not None:
        raise RuntimeError(f"Błąd publikacji zatwierdzonych danych: {delivery['error']}")
