"""HitL measurement: pause-to-decision time and HitL share.

Uses the real LangGraph HitL graph with an SQLite checkpoint and the same
simulation corpus as live_telemetry_eval. The operator delay is a fixed,
deterministic schedule, so this measures system pause/resume behaviour,
not human performance. Detection delay stays separate.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import socket
import subprocess
import tempfile
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langgraph.types import Command

from agent import build_hitl_graph, validate_pm10
from audit import canonical_json
from live_telemetry_eval import build_corpus, percentile

HITL_CLASSIFICATIONS = {"MISSING_MEASUREMENT", "UNKNOWN", "STATISTICAL_CHECK_REQUIRED"}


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


def run_evaluation(n: int = 100, operator_delay_s: float = 0.05) -> dict[str, Any]:
    corpus = build_corpus(n)
    corpus_sha256 = hashlib.sha256(canonical_json(corpus).encode()).hexdigest()
    pause_to_decision_ms: list[float] = []
    resume_overhead_ms: list[float] = []
    decisions: dict[str, int] = {}
    eligible = 0

    with tempfile.TemporaryDirectory() as tmp:
        graph = build_hitl_graph(str(Path(tmp) / "checkpoints.sqlite"))
        for record in corpus:
            state = {
                "station_id": "SLUPSK-001",
                "pm10_ug_m3": record["pm10_ug_m3"],
                "neighbour_status": record["neighbour_status"],
                "neighbour_median_pm10_ug_m3": record["neighbour_median_pm10_ug_m3"],
                "classification": "",
                "use_llm": False,
                "llm_description": "",
                "hitl_decision": "",
                "hitl_operator": "",
                "hitl_note": "",
                "event_id": str(uuid.uuid4()),
                "correlation_id": str(uuid.uuid4()),
                "city": "Słupsk",
                "is_simulation": True,
            }
            classification = validate_pm10(dict(state))["classification"]
            if classification not in HITL_CLASSIFICATIONS:
                continue
            eligible += 1
            config = {"configurable": {"thread_id": state["event_id"]}}
            paused_at = time.perf_counter()
            paused = graph.invoke(state, config=config)
            assert "__interrupt__" in paused, "Sprawa HitL nie zatrzymała się na pauzie"
            time.sleep(operator_delay_s)
            resume_started = time.perf_counter()
            resumed = graph.invoke(
                Command(
                    resume={
                        "decision": "ESCALATE",
                        "operator": "eval-operator",
                        "note": "Pomiar HitL, decyzja symulowana.",
                    }
                ),
                config=config,
            )
            finished = time.perf_counter()
            pause_to_decision_ms.append((finished - paused_at) * 1000.0)
            resume_overhead_ms.append((finished - resume_started) * 1000.0)
            label = resumed["hitl_decision"]
            decisions[label] = decisions.get(label, 0) + 1

    def stats(values: list[float]) -> dict[str, Any]:
        if not values:
            return {"n": 0}
        return {
            "n": len(values),
            "p50_ms": round(percentile(values, 50), 2),
            "p95_ms": round(percentile(values, 95), 2),
            "max_ms": round(max(values), 2),
        }

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "host": socket.gethostname(),
        "platform": platform.platform(),
        "git_commit": git_commit(),
        "is_simulation": True,
        "corpus_sha256": corpus_sha256,
        "corpus_n": n,
        "hitl_eligible_n": eligible,
        "hitl_share": round(eligible / n, 3) if n else None,
        "operator_delay_s": operator_delay_s,
        "pause_to_decision": stats(pause_to_decision_ms),
        "resume_overhead": stats(resume_overhead_ms),
        "decisions": decisions,
        "limitations": [
            "Operator delay is a fixed simulated schedule, not human performance.",
            "Simulation corpus, not GIOŚ ground truth.",
            "HitL share depends on the corpus scenario mix.",
            "Detection delay is measured separately in live telemetry.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    ptd = report["pause_to_decision"]
    overhead = report["resume_overhead"]
    lines = [
        "# HitL evaluation",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Host: {report['host']} ({report['platform']})",
        f"- Git commit: {report['git_commit']}",
        f"- Corpus SHA-256: {report['corpus_sha256']}",
        "- Simulation: yes",
        "",
        f"- Corpus N = {report['corpus_n']}, HitL eligible = "
        f"{report['hitl_eligible_n']}, share = {report['hitl_share']}",
        f"- Simulated operator delay: {report['operator_delay_s']} s",
        f"- Pause to decision: n = {ptd['n']}, p50 = {ptd['p50_ms']} ms, "
        f"p95 = {ptd['p95_ms']} ms, max = {ptd['max_ms']} ms",
        f"- Resume overhead: n = {overhead['n']}, p50 = {overhead['p50_ms']} ms, "
        f"p95 = {overhead['p95_ms']} ms, max = {overhead['max_ms']} ms",
        "",
        "## Limitations",
        "",
    ]
    lines += [f"- {item}" for item in report["limitations"]]
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="HitL evaluation.")
    parser.add_argument("--n", type=int, default=100)
    parser.add_argument("--operator-delay-s", type=float, default=0.05)
    parser.add_argument("--output-dir", default="../docs/evaluation")
    args = parser.parse_args()

    report = run_evaluation(args.n, args.operator_delay_s)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "hitl-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "hitl-report.md").write_text(
        render_markdown(report), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
