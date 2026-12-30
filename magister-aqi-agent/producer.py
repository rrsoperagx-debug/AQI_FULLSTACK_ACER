import argparse
import json
import uuid
from datetime import UTC, datetime

from confluent_kafka import Producer

from audit import add_integrity
from key_registry import active_key, init_registry
from signing import sign_event
from schemas import validate_event


def make_event(pm10_ug_m3: float | None = None, neighbour_median_pm10_ug_m3: float | None = None) -> dict:
    now = datetime.now(UTC).isoformat()
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.ingest.raw",
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": str(uuid.uuid4()),
        "causation_id": None,
        "source_id": "simulator-001",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "payload": {
            "pm10_ug_m3": pm10_ug_m3,
            "neighbour_status": "UNKNOWN" if pm10_ug_m3 is None or neighbour_median_pm10_ug_m3 is None else "OK",
            "neighbour_median_pm10_ug_m3": neighbour_median_pm10_ug_m3,
            "is_simulation": True,
        },
    }
    validate_event(event)
    registry = init_registry()
    key = active_key(registry)
    event = add_integrity(event, signer_id="simulator-001")
    event["integrity"]["key_id"] = key["key_id"]
    return sign_event(event, key["private_key_path"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Producent zdarzeń AQI.")
    parser.add_argument("--pm10", type=float, default=None)
    args = parser.parse_args()
    producer = Producer({"bootstrap.servers": "127.0.0.1:9092"})
    event = make_event(pm10_ug_m3=args.pm10)

    def delivery_report(err, msg):
        if err is not None:
            print(f"BŁĄD dostarczenia: {err}")
        else:
            print(
                f"Dostarczono: topic={msg.topic()} "
                f"partition={msg.partition()} offset={msg.offset()}"
            )

    producer.produce(
        "aqi.ingest.raw.v1",
        key=event["station_id"].encode("utf-8"),
        value=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        callback=delivery_report,
    )
    producer.flush(10)
    print(json.dumps(event, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
