import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_DIR = Path(__file__).parent / "schemas" / "v1"
PAYLOAD_SCHEMAS = {
    "aqi.ingest.raw": "ingest-raw.schema.json",
    "aqi.detection.events": "detection-event.schema.json",
    "aqi.hitl.decisions": "hitl-decision.schema.json",
    "aqi.audit.events": "audit-event.schema.json",
    "aqi.dlq": "dlq-event.schema.json",
    "aqi.publication.approved": "publication-approved.schema.json",
}


def _load_schema(filename: str) -> dict[str, Any]:
    return json.loads((SCHEMA_DIR / filename).read_text(encoding="utf-8"))


def _validate(instance: Any, schema: dict[str, Any]) -> None:
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.path))
    if errors:
        messages = "; ".join(error.message for error in errors)
        raise ValueError(messages)


def validate_event(event: dict[str, Any]) -> None:
    """Waliduje kopertę, payload i niezmienniki AQI."""
    _validate(event, _load_schema("envelope.schema.json"))

    event_type = event["event_type"]
    schema_filename = PAYLOAD_SCHEMAS.get(event_type)
    if schema_filename is None:
        raise ValueError(f"Nieznany typ zdarzenia: {event_type}")

    payload = event["payload"]
    _validate(payload, _load_schema(schema_filename))

    if payload.get("is_simulation") is not event["is_simulation"]:
        raise ValueError("is_simulation w kopercie i payloadzie musi być zgodne")

    if event_type == "aqi.ingest.raw":
        if payload.get("pm10_ug_m3") is None and payload.get("neighbour_status") not in {
            "OK",
            "UNKNOWN",
        }:
            raise ValueError("Brak PM10 wymaga jawnego statusu sąsiadów")

    if event_type == "aqi.detection.events":
        if payload.get("classification") == "ATTACK":
            raise ValueError("Anomalia statystyczna nie jest automatycznie atakiem")
