import json

from confluent_kafka import Consumer, Producer

from agent import build_hitl_graph
from audit import verify_integrity
from detection import build_detection_event, publish_detection_event
from dlq import build_dlq_event, publish_dlq
from schemas import validate_event
from key_registry import verify_with_registry
from worm import WormStore

CONSUMER_GROUP = "magister-aqi-agent-v1"


def process_event(event: dict, graph) -> dict:
    """Waliduje zdarzenie i zatrzymuje sprawę na decyzji HitL."""
    validate_event(event)
    verify_integrity(event)
    verify_with_registry(event)
    payload = event["payload"]
    config = {"configurable": {"thread_id": event["event_id"]}}
    result = graph.invoke(
        {
            "station_id": event["station_id"],
            "pm10_ug_m3": payload.get("pm10_ug_m3"),
            "neighbour_status": payload.get("neighbour_status", "UNKNOWN"),
            "neighbour_median_pm10_ug_m3": payload.get("neighbour_median_pm10_ug_m3"),
            "classification": "",
            "use_llm": False,
            "llm_description": "",
            "hitl_decision": "",
            "hitl_operator": "",
            "hitl_note": "",
            "event_id": event["event_id"],
            "correlation_id": event["correlation_id"],
            "city": event["city"],
            "is_simulation": event["is_simulation"],
            "detected_at": "",
        },
        config=config,
    )
    return result


def error_code_for(exc: Exception) -> str:
    message = str(exc)
    if "Ed25519" in message:
        return "INVALID_SIGNATURE"
    if "SHA-256" in message or "integrity" in message:
        return "INVALID_INTEGRITY"
    if isinstance(exc, json.JSONDecodeError):
        return "INVALID_JSON"
    return "VALIDATION_ERROR"


def handle_message(msg, graph, dlq_producer) -> dict:
    """Obsługuje wiadomość Kafki; błędy walidacji wysyła do DLQ."""
    raw_value = msg.value()
    event = None
    try:
        event = json.loads(raw_value.decode("utf-8"))
        result = process_event(event, graph)
        detection_event = build_detection_event(event, result)
        detection_delivery = publish_detection_event(dlq_producer, detection_event)
        print(
            "Zdarzenie detekcji opublikowane:",
            f"topic={detection_delivery['topic']}",
            f"partition={detection_delivery['partition']}",
            f"offset={detection_delivery['offset']}",
        )
        print("Zdarzenie detekcji:", detection_event["event_id"])
        worm = WormStore("audit-worm.jsonl")
        audit_record = worm.append(
            event,
            action="HITL_PAUSED",
            actor_id="magister-aqi-agent",
        )
        print("Odebrano:", json.dumps(event, ensure_ascii=False))
        print("Pauza HitL:", result)
        print("thread_id sprawy:", event["event_id"])
        print("Rekord WORM:", audit_record["payload"]["record_hash"])
        print("Rekordów WORM:", worm.verify())
        return {"status": "HITL_PAUSED", "event_id": event["event_id"]}
    except Exception as exc:
        error_code = error_code_for(exc)
        station_id = "UNKNOWN"
        city = "UNKNOWN"
        is_simulation = True
        correlation_id = None
        if isinstance(event, dict):
            station_id = str(event.get("station_id") or "UNKNOWN")
            city = str(event.get("city") or "UNKNOWN")
            is_simulation = bool(event.get("is_simulation", True))
            correlation_id = event.get("correlation_id")
        dlq_event = build_dlq_event(
            original_topic=msg.topic(),
            original_partition=msg.partition(),
            original_offset=msg.offset(),
            consumer_group=CONSUMER_GROUP,
            error_code=error_code,
            attempt_count=1,
            station_id=station_id,
            city=city,
            is_simulation=is_simulation,
            correlation_id=correlation_id,
        )
        publish_dlq(dlq_producer, dlq_event)
        print(f"Błąd konsumenta {error_code}: {exc}")
        print("Zdarzenie wysłane do DLQ:", dlq_event["event_id"])
        return {
            "status": "DLQ",
            "error_code": error_code,
            "dlq_event_id": dlq_event["event_id"],
        }


def main() -> None:
    consumer = Consumer(
        {
            "bootstrap.servers": "127.0.0.1:9092",
            "group.id": CONSUMER_GROUP,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    dlq_producer = Producer({"bootstrap.servers": "127.0.0.1:9092"})
    consumer.subscribe(["aqi.ingest.raw.v1"])
    graph = build_hitl_graph("checkpoints.sqlite")

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                print(f"BŁĄD konsumenta: {msg.error()}")
                continue
            handle_message(msg, graph, dlq_producer)
            consumer.commit(message=msg)
            break
    finally:
        consumer.close()


if __name__ == "__main__":
    main()
