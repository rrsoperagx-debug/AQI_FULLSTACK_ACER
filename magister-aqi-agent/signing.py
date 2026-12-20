import base64
import copy
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from audit import canonical_json, verify_integrity
from schemas import validate_event


def generate_keypair(private_path: str, public_path: str) -> None:
    """Generuje parę kluczy Ed25519, jeśli jeszcze nie istnieje."""
    private_file = Path(private_path)
    public_file = Path(public_path)
    private_file.parent.mkdir(parents=True, exist_ok=True)
    public_file.parent.mkdir(parents=True, exist_ok=True)

    if private_file.exists() and public_file.exists():
        return
    if private_file.exists() != public_file.exists():
        raise ValueError("Istnieje tylko jeden klucz z pary Ed25519")

    private_key = Ed25519PrivateKey.generate()
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    private_file.write_bytes(private_bytes)
    private_file.chmod(0o600)
    public_file.write_bytes(public_bytes)


def load_private_key(path: str) -> Ed25519PrivateKey:
    key = serialization.load_pem_private_key(Path(path).read_bytes(), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError("Klucz prywatny nie jest kluczem Ed25519")
    return key


def load_public_key(path: str) -> Ed25519PublicKey:
    key = serialization.load_pem_public_key(Path(path).read_bytes())
    if not isinstance(key, Ed25519PublicKey):
        raise ValueError("Klucz publiczny nie jest kluczem Ed25519")
    return key


def signing_payload(event: dict[str, Any]) -> bytes:
    """Treść podpisywana: zdarzenie bez samego podpisu."""
    unsigned = copy.deepcopy(event)
    integrity = unsigned.get("integrity", {})
    integrity["signature_ed25519"] = None
    unsigned["integrity"] = integrity
    return canonical_json(unsigned).encode("utf-8")


def sign_event(event: dict[str, Any], private_key_path: str) -> dict[str, Any]:
    """Podpisuje zdarzenie kluczem prywatnym Ed25519."""
    verify_integrity(event)
    signed = copy.deepcopy(event)
    private_key = load_private_key(private_key_path)
    signature = private_key.sign(signing_payload(signed))
    signed["integrity"]["signature_ed25519"] = base64.b64encode(signature).decode("ascii")
    validate_event(signed)
    return signed


def verify_signature(event: dict[str, Any], public_key_path: str) -> None:
    """Weryfikuje hash SHA-256 i podpis Ed25519 zdarzenia."""
    verify_integrity(event)
    signature_b64 = event.get("integrity", {}).get("signature_ed25519")
    if not signature_b64:
        raise ValueError("Brak podpisu Ed25519 w zdarzeniu")
    try:
        signature = base64.b64decode(signature_b64, validate=True)
    except Exception as exc:
        raise ValueError("Podpis Ed25519 nie jest poprawnym Base64") from exc
    public_key = load_public_key(public_key_path)
    try:
        public_key.verify(signature, signing_payload(event))
    except InvalidSignature as exc:
        raise ValueError("Podpis Ed25519 nie zgadza się z treścią zdarzenia") from exc
