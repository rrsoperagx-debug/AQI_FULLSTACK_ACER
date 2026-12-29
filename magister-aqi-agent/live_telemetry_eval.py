"""Repeatable live-telemetry measurement for the Zero Trust AQI prototype.

Measures the deterministic path only: schema validation, SHA-256 integrity,
Ed25519 signature verification, L1/L2 classification and WORM append.
No Kafka, no LLM, no HitL, no production secrets. All records are marked
as simulation.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import platform
import socket
import subprocess
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agent import validate_pm10
from audit import add_integrity, canonical_json, verify_integrity
from schemas import validate_event
from signing import generate_keypair, sign_event, verify_signature
from worm import WormStore

SCENARIOS = ("valid", "regional_high", "isolated_spike", "missing", "unknown")


def build_corpus(n: int = 100) -> list[dict[str, Any]]:
    """Deterministic simulation corpus, evenly split across scenarios."""
    corpus = []
    for i in range(n):
        scenario = SCENARIOS[i % len(SCENARIOS)]
        base = 18.0 + (i % 7)
        if scenario == "valid":
            pm10, median, status = base, base - 2.0, "OK"
        elif scenario == "regional_high":
            pm10, median, status = 80.0 + (i % 5), 78.0, "OK"
        elif scenario == "isolated_spike":
            pm10, median, status = 95.0 + (i % 5), 20.0, "OK"
        elif scenario == "missing":
            pm10, median, status = None, 21.0, "OK"
        else:
            pm10, median, status = base, None, "UNKNOWN"
        corpus.append(
            {
                "index": i,
                "scenario": scenario,
                "pm10_ug_m3": pm10,
                "neighbour_median_pm10_ug_m3": median,
                "neighbour_status": status,
            }
        )
    return corpus


def make_signed_event(record: dict[str, Any], private_key_path: str) -> dict[str, Any]:
    now = datetime.now(UTC).isoformat()
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.ingest.raw",
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": str(uuid.uuid4()),
        "causation_id": None,
        "source_id": "simulator-001",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "payload": {
            "pm10_ug_m3": record["pm10_ug_m3"],
            "neighbour_status": record["neighbour_status"],
            "is_simulation": True,
        },
    }
    validate_event(event)
    event = add_integrity(event, signer_id="simulator-001")
    event["integrity"]["key_id"] = "ephemeral-eval-key"
    return sign_event(event, private_key_path)


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    rank = max(1, math.ceil(pct / 100.0 * len(ordered)))
    return ordered[rank - 1]


def gate_check(raw: bytes, public_key_path: str) -> str:
    """Return 'ACCEPTED' or the rejection code, mirroring consumer checks."""
    try:
        event = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return "INVALID_JSON"
    try:
        validate_event(event)
    except Exception:
        return "VALIDATION_ERROR"
    try:
        verify_integrity(event)
    except Exception:
        return "INVALID_INTEGRITY"
    try:
        verify_signature(event, public_key_path)
    except Exception:
        return "INVALID_SIGNATURE"
    return "ACCEPTED"


def run_dlq_scenarios(private_key_path: str, public_key_path: str) -> dict[str, Any]:
    record = build_corpus(1)[0]
    good = make_signed_event(record, private_key_path)

    schema_bad = copy.deepcopy(good)
    schema_bad["payload"]["pm10_ug_m3"] = "not-a-number"

    integrity_bad = copy.deepcopy(good)
    integrity_bad["payload"]["pm10_ug_m3"] = 0

    signature_bad = copy.deepcopy(good)
    signature_bad["city"] = "Gdańsk"
    signature_bad = add_integrity(signature_bad, signer_id="simulator-001")
    signature_bad["integrity"]["key_id"] = "ephemeral-eval-key"

    unknown_type = copy.deepcopy(good)
    unknown_type["event_type"] = "aqi.unknown"

    mismatch = copy.deepcopy(good)
    mismatch["payload"]["is_simulation"] = False

    cases = {
        "INVALID_JSON": b"{not json",
        "SCHEMA_VIOLATION": json.dumps(schema_bad).encode(),
        "INVALID_INTEGRITY": json.dumps(integrity_bad).encode(),
        "INVALID_SIGNATURE": json.dumps(signature_bad).encode(),
        "UNKNOWN_EVENT_TYPE": json.dumps(unknown_type).encode(),
        "SIMULATION_MISMATCH": json.dumps(mismatch).encode(),
    }
    results = {name: gate_check(raw, public_key_path) for name, raw in cases.items()}
    rejected = sum(1 for code in results.values() if code != "ACCEPTED")
    return {
        "n": len(cases),
        "rejected": rejected,
        "false_bypasses": len(cases) - rejected,
        "results": results,
    }


def git_commit() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return out.stdout.strip() or None
    except Exception:
        return None


def run_evaluation(n: int = 100) -> dict[str, Any]:
    corpus = build_corpus(n)
    corpus_sha256 = hashlib.sha256(canonical_json(corpus).encode()).hexdigest()
    delays_ms: list[float] = []
    classifications: dict[str, int] = {}

    with tempfile.TemporaryDirectory() as tmp:
        private_key = str(Path(tmp) / "eval-private.pem")
        public_key = str(Path(tmp) / "eval-public.pem")
        generate_keypair(private_key, public_key)
        worm = WormStore(str(Path(tmp) / "audit-worm.jsonl"))

        for record in corpus:
            event = make_signed_event(record, private_key)
            ingested_at = datetime.fromisoformat(event["ingested_at"])
            validate_event(event)
            verify_integrity(event)
            verify_signature(event, public_key)
            result = validate_pm10(
                {
                    "station_id": event["station_id"],
                    "pm10_ug_m3": record["pm10_ug_m3"],
                    "neighbour_status": record["neighbour_status"],
                    "neighbour_median_pm10_ug_m3": record[
                        "neighbour_median_pm10_ug_m3"
                    ],
                    "event_id": event["event_id"],
                    "correlation_id": event["correlation_id"],
                    "city": event["city"],
                    "is_simulation": True,
                }
            )
            detected_at = datetime.fromisoformat(result["detected_at"])
            delays_ms.append((detected_at - ingested_at).total_seconds() * 1000.0)
            label = result["classification"]
            classifications[label] = classifications.get(label, 0) + 1
            worm.append(event, action="LIVE_TELEMETRY_EVAL", actor_id="eval")

        worm_verified = worm.verify()

        tamper_detected = False
        lines = Path(tmp, "audit-worm.jsonl").read_text(encoding="utf-8").splitlines()
        if lines:
            first = json.loads(lines[0])
            first["payload"]["action"] = "TAMPERED"
            tampered_path = Path(tmp) / "tampered.jsonl"
            tampered_path.write_text(
                "\n".join([canonical_json(first)] + lines[1:]) + "\n",
                encoding="utf-8",
            )
            try:
                WormStore(str(tampered_path)).verify()
            except Exception:
                tamper_detected = True

        dlq = run_dlq_scenarios(private_key, public_key)

    dd = {
        "n": len(delays_ms),
        "p50_ms": round(percentile(delays_ms, 50), 2),
        "p95_ms": round(percentile(delays_ms, 95), 2),
        "p99_ms": round(percentile(delays_ms, 99), 2),
        "max_ms": round(max(delays_ms), 2),
        "criterion_max_ms": 10000,
        "criterion_met": max(delays_ms) < 10000,
    }
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "host": socket.gethostname(),
        "platform": platform.platform(),
        "git_commit": git_commit(),
        "is_simulation": True,
        "corpus_sha256": corpus_sha256,
        "detection_delay": dd,
        "classifications": classifications,
        "worm": {
            "records_written": n,
            "records_verified": worm_verified,
            "tamper_detected": tamper_detected,
        },
        "dlq": dlq,
        "limitations": [
            "Simulation corpus, not GIOŚ ground truth.",
            "Deterministic path only: no Kafka, LLM or HitL time.",
            "Ephemeral evaluation key, not the production key registry.",
            "Local append-only JSONL WORM prototype, not legal retention.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    dd = report["detection_delay"]
    worm = report["worm"]
    dlq = report["dlq"]
    lines = [
        "# Live telemetry evaluation",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Host: {report['host']} ({report['platform']})",
        f"- Git commit: {report['git_commit']}",
        f"- Corpus SHA-256: {report['corpus_sha256']}",
        "- Simulation: yes",
        "",
        "## Detection delay",
        "",
        f"- N = {dd['n']}, p50 = {dd['p50_ms']} ms, p95 = {dd['p95_ms']} ms, "
        f"p99 = {dd['p99_ms']} ms, max = {dd['max_ms']} ms",
        f"- Criterion max < {dd['criterion_max_ms']} ms: "
        f"{'met' if dd['criterion_met'] else 'NOT met'}",
        "",
        "## Classifications",
        "",
    ]
    for label, count in sorted(report["classifications"].items()):
        lines.append(f"- {label}: {count}")
    lines += [
        "",
        "## WORM",
        "",
        f"- Written: {worm['records_written']}, verified: {worm['records_verified']}, "
        f"tamper detected: {worm['tamper_detected']}",
        "",
        "## DLQ gate",
        "",
        f"- Rejected: {dlq['rejected']}/{dlq['n']}, "
        f"false bypasses: {dlq['false_bypasses']}",
    ]
    for name, code in dlq["results"].items():
        lines.append(f"- {name}: {code}")
    lines += ["", "## Limitations", ""]
    lines += [f"- {item}" for item in report["limitations"]]
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Live telemetry evaluation.")
    parser.add_argument("--n", type=int, default=100)
    parser.add_argument("--output-dir", default="../docs/evaluation")
    args = parser.parse_args()

    report = run_evaluation(args.n)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "live-telemetry-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "live-telemetry-report.md").write_text(
        render_markdown(report), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
