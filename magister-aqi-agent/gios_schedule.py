import json
import subprocess
import sys
from pathlib import Path

from gios_adapter import (
    build_gios_event,
    fetch_measurements,
    fetch_neighbour_measurements,
    latest_available_measurement,
)

STATE_PATH = Path("secrets/gios-state.json")


def load_state(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(state: dict, path: Path = STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    path.chmod(0o600)


def should_publish(measurement: dict, state: dict) -> bool:
    return state.get("last_measurement_time") != measurement.get("Data")


def main() -> int:
    measurements = fetch_measurements()
    measurement = latest_available_measurement(measurements)
    state = load_state()
    if not should_publish(measurement, state):
        print(f"Pomiar GIOŚ już przetworzony: {measurement['Data']}")
        return 0

    neighbour_measurements = fetch_neighbour_measurements()
    event = build_gios_event(measurement, neighbour_measurements)

    from confluent_kafka import Producer

    producer = Producer({"bootstrap.servers": "127.0.0.1:9092"})
    delivery = {}

    def on_delivery(err, msg):
        if err is not None:
            delivery["error"] = str(err)
        else:
            delivery["topic"] = msg.topic()
            delivery["partition"] = msg.partition()
            delivery["offset"] = msg.offset()

    producer.produce(
        "aqi.ingest.raw.v1",
        key=event["station_id"].encode("utf-8"),
        value=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        callback=on_delivery,
    )
    producer.flush(10)
    if "error" in delivery:
        raise RuntimeError(delivery["error"])

    print("Opublikowano pomiar GIOŚ:", measurement)
    print("Kafka:", delivery)

    result = subprocess.run(
        [sys.executable, "consumer.py"],
        timeout=60,
        check=False,
    )
    if result.returncode != 0:
        print("Konsument zakończył się błędem:", result.returncode)
        return result.returncode

    save_state({
        "last_measurement_time": measurement["Data"],
        "last_event_id": event["event_id"],
        "station_id": event["station_id"],
    })
    print("Zapisano stan harmonogramu GIOŚ:", measurement["Data"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
