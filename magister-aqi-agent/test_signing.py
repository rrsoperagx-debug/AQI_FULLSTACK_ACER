import copy

import pytest

from producer import make_event
from key_registry import verify_with_registry
from signing import generate_keypair, sign_event, verify_signature
from audit import add_integrity


def test_producer_event_has_valid_ed25519_signature():
    event = make_event()
    assert event["integrity"]["signature_ed25519"]
    verify_with_registry(event)


def test_tampered_event_fails_signature_verification():
    event = make_event()
    tampered = copy.deepcopy(event)
    tampered["city"] = "Gdańsk"
    with pytest.raises(ValueError, match="Ed25519"):
        verify_signature(tampered, "secrets/simulator-001-public.pem")


def test_wrong_public_key_fails_verification(tmp_path):
    event = make_event()
    private_path = str(tmp_path / "other-private.pem")
    public_path = str(tmp_path / "other-public.pem")
    generate_keypair(private_path, public_path)
    with pytest.raises(ValueError, match="Ed25519"):
        verify_signature(event, public_path)


def test_sign_event_requires_existing_integrity(tmp_path):
    event = make_event()
    unsigned = copy.deepcopy(event)
    unsigned.pop("integrity")
    private_path = str(tmp_path / "private.pem")
    public_path = str(tmp_path / "public.pem")
    generate_keypair(private_path, public_path)
    with pytest.raises(ValueError, match="integrity"):
        sign_event(unsigned, private_path)
