import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from audit import add_integrity
from key_registry import (
    active_key,
    init_registry,
    load_registry,
    revoke_key,
    rotate_key,
    save_registry,
    verify_with_registry,
)
from signing import generate_keypair, sign_event


def make_event(private_path: str, key_id: str, occurred_at: datetime):
    event = {
        "event_id": "b69a33b8-5576-4ce9-81fe-5eff99a9292e",
        "event_type": "aqi.ingest.raw",
        "schema_version": "v1",
        "occurred_at": occurred_at.isoformat(),
        "ingested_at": occurred_at.isoformat(),
        "correlation_id": "ede6070e-55fe-4f7d-a7c9-e28b99be0ddc",
        "causation_id": None,
        "source_id": "simulator-001",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "payload": {
            "pm10_ug_m3": None,
            "neighbour_status": "UNKNOWN",
            "is_simulation": True,
        },
        "integrity": {
            "payload_sha256": "",
            "signature_ed25519": None,
            "signer_id": "simulator-001",
        },
    }
    event = add_integrity(event, signer_id="simulator-001")
    event["integrity"]["key_id"] = key_id
    return sign_event(event, private_path)


def setup_registry(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("secrets").mkdir()
    generate_keypair(
        "secrets/simulator-001-private.pem",
        "secrets/simulator-001-public.pem",
    )
    registry_path = Path("secrets/key-registry.json")
    init_registry(registry_path)
    return registry_path


def test_active_key_verifies_event(tmp_path, monkeypatch):
    registry_path = setup_registry(tmp_path, monkeypatch)
    key = active_key(load_registry(registry_path))
    event = make_event(
        key["private_key_path"],
        key["key_id"],
        datetime.now(UTC) + timedelta(seconds=1),
    )
    verify_with_registry(event, registry_path)


def test_rotated_key_rejects_new_event(tmp_path, monkeypatch):
    registry_path = setup_registry(tmp_path, monkeypatch)
    old_key = active_key(load_registry(registry_path))
    rotate_key(registry_path)
    event = make_event(
        old_key["private_key_path"],
        old_key["key_id"],
        datetime.now(UTC) + timedelta(seconds=1),
    )
    with pytest.raises(ValueError, match="po rotacji"):
        verify_with_registry(event, registry_path)


def test_revoked_key_is_rejected(tmp_path, monkeypatch):
    registry_path = setup_registry(tmp_path, monkeypatch)
    key = active_key(load_registry(registry_path))
    event = make_event(
        key["private_key_path"],
        key["key_id"],
        datetime.now(UTC) + timedelta(seconds=1),
    )
    revoke_key(key["key_id"], "test kompromitacji", registry_path)
    with pytest.raises(ValueError, match="odwołany"):
        verify_with_registry(event, registry_path)
