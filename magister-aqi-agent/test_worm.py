import json

import pytest

from producer import make_event
from worm import WormStore


def test_worm_appends_hash_chained_records(tmp_path):
    store = WormStore(str(tmp_path / "audit-worm.jsonl"))
    event = make_event()

    first = store.append(event, action="INGEST_RECEIVED", actor_id="agent")
    second = store.append(event, action="HITL_PAUSED", actor_id="agent")

    assert store.verify() == 2
    assert first["payload"]["previous_hash"] is None
    assert second["payload"]["previous_hash"] == first["payload"]["record_hash"]


def test_worm_detects_tampered_record(tmp_path):
    path = tmp_path / "audit-worm.jsonl"
    store = WormStore(str(path))
    event = make_event()
    store.append(event, action="INGEST_RECEIVED", actor_id="agent")
    store.append(event, action="HITL_PAUSED", actor_id="agent")

    lines = path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["payload"]["action"] = "TAMPERED"
    lines[0] = json.dumps(record, ensure_ascii=False, sort_keys=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with pytest.raises(ValueError):
        store.verify()


def test_worm_rejects_append_after_chain_break(tmp_path):
    path = tmp_path / "audit-worm.jsonl"
    store = WormStore(str(path))
    event = make_event()
    store.append(event, action="INGEST_RECEIVED", actor_id="agent")

    lines = path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["payload"]["previous_hash"] = "0" * 64
    path.write_text(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match="WORM|SHA-256|łańcuch"):
        store.append(event, action="HITL_PAUSED", actor_id="agent")
