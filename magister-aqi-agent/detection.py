import json
import uuid
from datetime import UTC, datetime
from typing import Any

from audit import add_integrity
from schemas import validate_event

DETECTION_TOPIC = "aqi.detection.events.v1"

REASON_CODES = {
    "MISSING_MEASUREMENT": "PM10_NULL",
    "UNKNOWN": "NEIGHBOUR_STATUS_UNKNOWN",
    "STATISTICAL_CHECK_REQUIRED": "STATISTICAL_VERIFICATION_REQUIRED",
    "STATISTICAL_ANOMALY": "STATISTICAL_ANOMALY_DETECTED",
    "VALID": "MEASUREMENT_VALID",
}


def build_detection_event(source_event: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    """Buduje zdarzenie detekcji zgodne z schemas/v1."""
    detected_at = result["detected_at"]
    occurred_at = datetime.fromisoformat(source_event["occurred_at"])
    detected_dt = datetime.fromisoformat(detected_at)
    detection_delay_ms = max(
        0.0,
        (detected_dt - occurred_at).total_seconds() * 1000,
    )
    now = datetime.now(UTC).isoformat()
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.detection.events",
        "schema_version": "v1",
        "occurred_at": detected_at,
        "ingested_at": now,
        "correlation_id": source_event["correlation_id"],
        "causation_id": source_event["event_id"],
        "source_id": "magister-aqi-agent",
        "station_id": source_event["station_id"],
        "city": source_event["city"],
        "is_simulation": source_event["is_simulation"],
        "payload": {
            "classification": result["classification"],
            "detected_at": detected_at,
            "detection_delay_ms": detection_delay_ms,
            "is_simulation": source_event["is_simulation"],
            "reason_code": REASON_CODES.get(result["classification"]),
        },
        "integrity": {
            "payload_sha256": "",
            "signature_ed25519": None,
            "signer_id": "magister-aqi-agent",
        },
    }
    event = add_integrity(event, signer_id="magister-aqi-agent")
    validate_event(event)
    return event


def publish_detection_event(producer, event: dict[str, Any]) -> dict[str, Any]:
    """Publikuje zdarzenie detekcji i czeka na potwierdzenie brokera."""
    validate_event(event)
    delivery: dict[str, Any] = {}

    def on_delivery(err, msg):
        if err is not None:
            delivery["error"] = str(err)
        else:
            delivery["topic"] = msg.topic()
            delivery["partition"] = msg.partition()
            delivery["offset"] = msg.offset()

    producer.produce(
        DETECTION_TOPIC,
        key=event["station_id"].encode("utf-8"),
        value=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        callback=on_delivery,
    )
    producer.flush(10)
    if "error" in delivery:
        raise RuntimeError(f"Błąd publikacji detekcji: {delivery['error']}")
    if "offset" not in delivery:
        raise RuntimeError("Brak potwierdzenia publikacji detekcji z Kafki")
    return delivery
