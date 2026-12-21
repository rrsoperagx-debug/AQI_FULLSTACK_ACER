import argparse
import json
import urllib.request
import statistics
import uuid
from datetime import UTC, datetime
from zoneinfo import ZoneInfo
from typing import Any

from audit import add_integrity
from key_registry import active_key, init_registry
from schemas import validate_event
from signing import sign_event

BASE_URL = "https://api.gios.gov.pl/pjp-api/v1/rest"
STATION_ID = 725
STATION_CODE = "PmSlupKniazi"
SENSOR_ID = 16071
CITY = "Słupsk"
SOURCE_ID = "gios-adapter-001"
WARSAW = ZoneInfo("Europe/Warsaw")
NEIGHBOUR_SENSORS = {
    "PmGdyPorebsk": 4715,
    "PmSopBiPlowc": 26219,
    "PmGdaWyzwole": 4706,
}

PROJECT_PM10_STATIONS = (
    {
        "station_numeric_id": 16180,
        "station_id": "PmGdaGrunwal",
        "city": "Gdańsk",
        "name": "Gdańsk, Al. Grunwaldzka",
        "sensor_id": 26171,
    },
    {
        "station_numeric_id": 20347,
        "station_id": "PmGdaLaweWzg",
        "city": "Gdańsk",
        "name": "Gdańsk, ul. Lawendowe Wzgórze",
        "sensor_id": 31623,
    },
    {
        "station_numeric_id": 736,
        "station_id": "PmGdaLeczkow",
        "city": "Gdańsk",
        "name": "Gdańsk, ul. Leczkowa",
        "sensor_id": 4761,
    },
    {
        "station_numeric_id": 729,
        "station_id": "PmGdaPowWars",
        "city": "Gdańsk",
        "name": "Gdańsk, ul. Powstańców Warszawskich",
        "sensor_id": 4681,
    },
    {
        "station_numeric_id": 731,
        "station_id": "PmGdaWyzwole",
        "city": "Gdańsk",
        "name": "Gdańsk, ul. Wyzwolenia",
        "sensor_id": 4706,
    },
    {
        "station_numeric_id": 732,
        "station_id": "PmGdyPorebsk",
        "city": "Gdynia",
        "name": "Gdynia, ul. Porębskiego",
        "sensor_id": 4715,
    },
    {
        "station_numeric_id": 16242,
        "station_id": "PmSopBiPlowc",
        "city": "Sopot",
        "name": "Sopot, ul. Bitwy Pod Płowcami",
        "sensor_id": 26219,
    },
    {
        "station_numeric_id": 725,
        "station_id": "PmSlupKniazi",
        "city": "Słupsk",
        "name": "Słupsk, ul. Kniaziewicza",
        "sensor_id": 16071,
    },
)

PROJECT_COVERAGE_GAPS = (
    {
        "city": "Ustka",
        "station_numeric_id": None,
        "station_id": None,
        "name": None,
        "reason": "Brak stacji GIOŚ w rejestrze miast projektu",
    },
    {
        "city": "Gdańsk",
        "station_numeric_id": 706,
        "station_id": "PmGdaPowWiel",
        "name": "Gdańsk, ul. Powstańców Wielkopolskich",
        "reason": "Stacja GIOŚ bez stanowiska PM10",
    },
)


def get_json(url: str) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/ld+json, application/json",
            "User-Agent": "magister-aqi-agent/0.1",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_measurements(sensor_id: int = SENSOR_ID, size: int = 20) -> list[dict[str, Any]]:
    data = get_json(f"{BASE_URL}/data/getData/{sensor_id}?page=0&size={size}")
    return data.get("Lista danych pomiarowych", [])


def latest_measurement(measurements: list[dict[str, Any]]) -> dict[str, Any]:
    if not measurements:
        raise ValueError("GIOŚ nie zwróciło danych pomiarowych")
    return measurements[0]


def latest_available_measurement(measurements: list[dict[str, Any]]) -> dict[str, Any]:
    for measurement in measurements:
        if measurement.get("Wartość") is not None:
            return measurement
    return latest_measurement(measurements)


def parse_gios_time(value: str) -> datetime:
    local = datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=WARSAW)
    return local.astimezone(UTC)


def neighbour_values_for_time(
    measurement_time: str,
    neighbour_measurements: dict[str, list[dict[str, Any]]],
) -> dict[str, float]:
    values = {}
    for station_code, measurements in neighbour_measurements.items():
        for measurement in measurements:
            if measurement.get("Data") == measurement_time and measurement.get("Wartość") is not None:
                values[station_code] = float(measurement["Wartość"])
                break
    return values


def neighbour_status(values: dict[str, float]) -> str:
    return "OK" if len(values) >= 2 else "UNKNOWN"


def neighbour_median(values: dict[str, float]) -> float | None:
    if not values:
        return None
    return round(float(statistics.median(values.values())), 3)


def fetch_neighbour_measurements() -> dict[str, list[dict[str, Any]]]:
    return {
        station_code: fetch_measurements(sensor_id=sensor_id)
        for station_code, sensor_id in NEIGHBOUR_SENSORS.items()
    }


def build_gios_event(
    measurement: dict[str, Any],
    neighbour_measurements: dict[str, list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    occurred_at = parse_gios_time(measurement["Data"]).isoformat()
    now = datetime.now(UTC).isoformat()
    registry = init_registry()
    try:
        key = active_key(registry, signer_id=SOURCE_ID)
    except ValueError:
        key = active_key(registry)
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.ingest.raw",
        "schema_version": "v1",
        "occurred_at": occurred_at,
        "ingested_at": now,
        "correlation_id": str(uuid.uuid4()),
        "causation_id": None,
        "source_id": SOURCE_ID,
        "station_id": STATION_CODE,
        "city": CITY,
        "is_simulation": False,
        "payload": {
            "pm10_ug_m3": measurement.get("Wartość"),
            "neighbour_status": neighbour_status(
                neighbour_values_for_time(
                    measurement["Data"],
                    neighbour_measurements or {},
                )
            ),
            "is_simulation": False,
        },
        "integrity": {
            "payload_sha256": "",
            "signature_ed25519": None,
            "signer_id": key["signer_id"],
        },
    }
    event = add_integrity(event, signer_id=key["signer_id"])
    event["integrity"]["key_id"] = key["key_id"]
    event = sign_event(event, key["private_key_path"])
    validate_event(event)
    return event


def main() -> None:
    parser = argparse.ArgumentParser(description="Adapter rzeczywistych danych PM10 z GIOŚ")
    parser.add_argument(
        "--latest-available",
        action="store_true",
        help="Pomiń najnowszy slot null i użyj najnowszego dostępnego pomiaru",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Opublikuj zdarzenie na topic aqi.ingest.raw.v1",
    )
    args = parser.parse_args()

    measurements = fetch_measurements()
    measurement = (
        latest_available_measurement(measurements)
        if args.latest_available
        else latest_measurement(measurements)
    )
    neighbour_measurements = fetch_neighbour_measurements()
    values = neighbour_values_for_time(measurement["Data"], neighbour_measurements)
    print("Sąsiedzi PM10:", values)
    print("Mediana sąsiadów PM10:", neighbour_median(values))
    print("Status sąsiadów:", neighbour_status(values))
    event = build_gios_event(measurement, neighbour_measurements)
    print(json.dumps(event, indent=2, ensure_ascii=False))

    if args.publish:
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
        print("Opublikowano do Kafki:", delivery)


if __name__ == "__main__":
    main()
