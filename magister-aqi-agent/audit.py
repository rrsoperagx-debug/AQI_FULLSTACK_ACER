import copy
import hashlib
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from schemas import validate_event


def canonical_json(value: Any) -> str:
    """Zwraca stabilny JSON do hashowania."""
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def sha256_hex(value: Any) -> str:
    data = canonical_json(value).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def payload_sha256(event: dict[str, Any]) -> str:
    return sha256_hex(event["payload"])


def add_integrity(event: dict[str, Any], signer_id: str) -> dict[str, Any]:
    """Dodaje hash payloadu do koperty zdarzenia."""
    signed = copy.deepcopy(event)
    signed["integrity"] = {
        "payload_sha256": payload_sha256(signed),
        "signature_ed25519": None,
        "signer_id": signer_id,
    }
    validate_event(signed)
    return signed


def verify_integrity(event: dict[str, Any]) -> None:
    """Sprawdza, czy payload nie został zmieniony po policzeniu hasha."""
    integrity = event.get("integrity")
    if not isinstance(integrity, dict):
        raise ValueError("Brak pola integrity w zdarzeniu")
    expected = integrity.get("payload_sha256")
    actual = payload_sha256(event)
    if expected != actual:
        raise ValueError("Hash payloadu SHA-256 nie zgadza się z treścią zdarzenia")


def build_audit_event(
    source_event: dict[str, Any],
    *,
    action: str,
    actor_id: str,
    previous_hash: str | None = None,
) -> dict[str, Any]:
    """Buduje zdarzenie audytowe powiązane hashem z poprzednim rekordem."""
    verify_integrity(source_event)
    now = datetime.now(UTC).isoformat()
    payload = {
        "entity_id": source_event["event_id"],
        "action": action,
        "actor_id": actor_id,
        "is_simulation": source_event["is_simulation"],
        "previous_hash": previous_hash,
        "record_hash": None,
    }
    payload["record_hash"] = sha256_hex(
        {
            "source_event_id": source_event["event_id"],
            "source_payload_sha256": source_event["integrity"]["payload_sha256"],
            "action": action,
            "actor_id": actor_id,
            "previous_hash": previous_hash,
        }
    )
    audit_event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.audit.events",
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": source_event["correlation_id"],
        "causation_id": source_event["event_id"],
        "source_id": "magister-aqi-agent",
        "station_id": source_event["station_id"],
        "city": source_event["city"],
        "is_simulation": source_event["is_simulation"],
        "payload": payload,
    }
    audit_event = add_integrity(audit_event, signer_id=actor_id)
    validate_event(audit_event)
    return audit_event
