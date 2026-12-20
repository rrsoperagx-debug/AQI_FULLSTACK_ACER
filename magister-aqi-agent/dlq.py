import json
import uuid
from datetime import UTC, datetime
from typing import Any

from audit import add_integrity
from schemas import validate_event


def build_dlq_event(
    *,
    original_topic: str,
    original_partition: int,
    original_offset: int,
    consumer_group: str,
    error_code: str,
    attempt_count: int = 1,
    station_id: str = "UNKNOWN",
    city: str = "UNKNOWN",
    is_simulation: bool = True,
    correlation_id: str | None = None,
) -> dict[str, Any]:
    """Buduje zdarzenie DLQ zgodne z kontraktami schemas/v1."""
    now = datetime.now(UTC).isoformat()
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.dlq",
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": correlation_id or str(uuid.uuid4()),
        "causation_id": None,
        "source_id": "magister-aqi-agent",
        "station_id": station_id,
        "city": city,
        "is_simulation": is_simulation,
        "payload": {
            "original_topic": original_topic,
            "original_partition": original_partition,
            "original_offset": original_offset,
            "consumer_group": consumer_group,
            "error_code": error_code,
            "attempt_count": attempt_count,
            "is_simulation": is_simulation,
        },
    }
    event = add_integrity(event, signer_id="magister-aqi-agent")
    validate_event(event)
    return event


def publish_dlq(producer, dlq_event: dict[str, Any]) -> None:
    """Publikuje zdarzenie DLQ i czeka na potwierdzenie brokera."""
    validate_event(dlq_event)
    delivery = {"error": None}

    def delivery_report(err, msg):
        delivery["error"] = err
        if err is None:
            print(
                f"DLQ: topic={msg.topic()} "
                f"partition={msg.partition()} offset={msg.offset()}"
            )

    producer.produce(
        "aqi.dlq.v1",
        key=dlq_event["station_id"].encode("utf-8"),
        value=json.dumps(dlq_event, ensure_ascii=False).encode("utf-8"),
        callback=delivery_report,
    )
    remaining = producer.flush(10)
    if remaining:
        raise RuntimeError("Nie udało się dostarczyć zdarzenia DLQ do Kafki")
    if delivery["error"] is not None:
        raise RuntimeError(f"Błąd dostarczenia DLQ: {delivery['error']}")
