import json
import os
from pathlib import Path
from typing import Any

from audit import build_audit_event, canonical_json, verify_integrity
from schemas import validate_event


class WormStore:
    """Lokalny append-only magazyn audytu WORM w formacie JSONL."""

    def __init__(self, path: str = "audit-worm.jsonl") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)

    def _records(self) -> list[dict[str, Any]]:
        records = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                records.append(json.loads(line))
        return records

    def last_hash(self) -> str | None:
        records = self._records()
        if not records:
            return None
        return records[-1]["payload"]["record_hash"]

    def append(
        self,
        source_event: dict[str, Any],
        *,
        action: str,
        actor_id: str,
    ) -> dict[str, Any]:
        """Dopisuje rekord audytowy na końcu pliku i wymusza zapis na dysk."""
        self.verify()
        audit_event = build_audit_event(
            source_event,
            action=action,
            actor_id=actor_id,
            previous_hash=self.last_hash(),
        )
        line = canonical_json(audit_event) + "\n"
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, line.encode("utf-8"))
            os.fsync(fd)
        finally:
            os.close(fd)
        return audit_event

    def verify(self) -> int:
        """Weryfikuje kontrakty, hashe payloadów i łańcuch rekordów."""
        previous_hash = None
        records = self._records()
        for index, record in enumerate(records, start=1):
            validate_event(record)
            verify_integrity(record)
            payload = record["payload"]
            if payload.get("previous_hash") != previous_hash:
                raise ValueError(
                    f"Przerwany łańcuch WORM w rekordzie {index}: "
                    "previous_hash nie zgadza się z poprzednim record_hash"
                )
            if not payload.get("record_hash"):
                raise ValueError(f"Brak record_hash w rekordzie WORM {index}")
            previous_hash = payload["record_hash"]
        return len(records)
