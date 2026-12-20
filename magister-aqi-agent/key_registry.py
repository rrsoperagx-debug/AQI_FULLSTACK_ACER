import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from signing import generate_keypair, verify_signature

REGISTRY_PATH = Path("secrets/key-registry.json")
SIGNER_ID = "simulator-001"


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    if not path.exists():
        return {"keys": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_registry(registry: dict[str, Any], path: Path = REGISTRY_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    path.chmod(0o600)


def active_key(registry: dict[str, Any], signer_id: str = SIGNER_ID) -> dict[str, Any]:
    for key in registry["keys"]:
        if key["signer_id"] == signer_id and key["status"] == "ACTIVE":
            return key
    raise ValueError(f"Brak aktywnego klucza Ed25519 dla {signer_id}")


def find_key(
    registry: dict[str, Any],
    signer_id: str,
    key_id: str | None = None,
) -> dict[str, Any]:
    candidates = [
        key for key in registry["keys"]
        if key["signer_id"] == signer_id
        and (key_id is None or key["key_id"] == key_id)
    ]
    if not candidates:
        raise ValueError(f"Nieznany klucz Ed25519 dla {signer_id}")
    return candidates[-1]


def init_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    registry = load_registry(path)
    if registry["keys"]:
        return registry
    private_path = Path("secrets/simulator-001-private.pem")
    public_path = Path("secrets/simulator-001-public.pem")
    if not private_path.exists() or not public_path.exists():
        generate_keypair(str(private_path), str(public_path))
    registry["keys"].append({
        "signer_id": SIGNER_ID,
        "key_id": "simulator-001-v1",
        "status": "ACTIVE",
        "private_key_path": str(private_path),
        "public_key_path": str(public_path),
        "valid_from": now_iso(),
        "valid_until": None,
        "revoked_at": None,
        "revocation_reason": None,
    })
    save_registry(registry, path)
    return registry


def rotate_key(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    registry = init_registry(path)
    current = active_key(registry)
    version = len([
        key for key in registry["keys"]
        if key["signer_id"] == SIGNER_ID
    ]) + 1
    key_id = f"simulator-001-v{version}"
    private_path = Path(f"secrets/{key_id}-private.pem")
    public_path = Path(f"secrets/{key_id}-public.pem")
    generate_keypair(str(private_path), str(public_path))
    rotated_at = now_iso()
    current["status"] = "ROTATED"
    current["valid_until"] = rotated_at
    new_key = {
        "signer_id": SIGNER_ID,
        "key_id": key_id,
        "status": "ACTIVE",
        "private_key_path": str(private_path),
        "public_key_path": str(public_path),
        "valid_from": rotated_at,
        "valid_until": None,
        "revoked_at": None,
        "revocation_reason": None,
    }
    registry["keys"].append(new_key)
    save_registry(registry, path)
    return new_key


def revoke_key(
    key_id: str,
    reason: str,
    path: Path = REGISTRY_PATH,
) -> dict[str, Any]:
    registry = init_registry(path)
    for key in registry["keys"]:
        if key["key_id"] == key_id:
            key["status"] = "REVOKED"
            key["revoked_at"] = now_iso()
            key["revocation_reason"] = reason
            save_registry(registry, path)
            return key
    raise ValueError(f"Nieznany klucz Ed25519: {key_id}")


def verify_with_registry(
    event: dict[str, Any],
    path: Path = REGISTRY_PATH,
) -> None:
    registry = init_registry(path)
    integrity = event.get("integrity") or {}
    signer_id = integrity.get("signer_id")
    if not signer_id:
        raise ValueError("Brak signer_id w zdarzeniu")
    key_id = integrity.get("key_id")
    key = find_key(registry, signer_id, key_id)
    if key["status"] == "REVOKED":
        raise ValueError(f"Klucz Ed25519 odwołany: {key['key_id']}")
    occurred_at = datetime.fromisoformat(event.get("ingested_at") or event["occurred_at"])
    valid_from = datetime.fromisoformat(key["valid_from"])
    if occurred_at < valid_from:
        raise ValueError(f"Klucz Ed25519 użyty przed okresem ważności: {key['key_id']}")
    if key["valid_until"]:
        valid_until = datetime.fromisoformat(key["valid_until"])
        if occurred_at > valid_until:
            raise ValueError(f"Klucz Ed25519 użyty po rotacji: {key['key_id']}")
    verify_signature(event, key["public_key_path"])
