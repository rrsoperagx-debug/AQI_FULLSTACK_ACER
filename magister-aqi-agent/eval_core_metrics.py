"""Build the core evaluation table (rows 1-11, 24-25) from repository reports.

Sources, no invented input schema:
- EVALUATION_GROUND_TRUTH.md (offline L1 / L1+L2 / L1+L2+deviation)
- ../docs/evaluation/live-telemetry-report.json (DD, WORM, DLQ gate)

HitL rows stay "Brak danych" until a real HitL measurement exists.
Ustka has no PM10 station in the registry, so no Slupsk-Ustka subcluster
is reported.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROW_RE = re.compile(
    r"^\|\s*(?P<variant>[^|]+?)\s*\|\s*(?P<tp>\d+)\s*\|\s*(?P<fp>\d+)\s*\|"
    r"\s*(?P<tn>\d+)\s*\|\s*(?P<fn>\d+)\s*\|\s*(?P<unknown>\d+)\s*\|"
    r"\s*(?P<precision>[\d.]+)\s*\|\s*(?P<recall>[\d.]+)\s*\|"
    r"\s*(?P<f1>[\d.]+)\s*\|\s*(?P<fpr>[\d.]+)\s*\|"
    r"\s*(?P<coverage>[\d.]+)\s*\|\s*(?P<ci>[^|]+?)\s*\|$",
    re.MULTILINE,
)

VARIANTS = {
    "L1, próg 50": "L1",
    "L1+L2, próg 50": "L1+L2",
    "L1+L2+odchylenie": "L1+L2+odchylenie",
}


def parse_offline_report(text: str) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    for match in ROW_RE.finditer(text):
        label = VARIANTS.get(match.group("variant").strip())
        if label is None:
            continue
        row = {key: match.group(key) for key in match.groupdict()}
        for key in ("tp", "fp", "tn", "fn", "unknown"):
            row[key] = int(row[key])
        for key in ("precision", "recall", "f1", "fpr", "coverage"):
            row[key] = float(row[key])
        row["n"] = row["tp"] + row["fp"] + row["tn"] + row["fn"] + row["unknown"]
        results[label] = row
    missing = set(VARIANTS.values()) - set(results)
    if missing:
        raise ValueError(f"Brak wariantów w raporcie offline: {sorted(missing)}")
    return results


def fmt(value: float, decimals: int = 3) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def check(value: float, threshold: float, greater: bool) -> str:
    ok = value > threshold if greater else value < threshold
    return "Tak" if ok else "Nie"


def build_table(
    offline: dict[str, dict[str, Any]],
    live: dict[str, Any],
    hitl: dict[str, Any] | None = None,
) -> str:
    lines = [
        "| # | Warstwa | Metryka | Kryterium | Wynik | N | Spełnione? | Uwagi |",
        "|---|---|---|---|---|---:|---|---|",
    ]
    row_no = 0
    for label in ("L1", "L1+L2", "L1+L2+odchylenie"):
        r = offline[label]
        counts = (
            f"TP={r['tp']}, FP={r['fp']}, TN={r['tn']}, FN={r['fn']}, "
            f"UNKNOWN={r['unknown']}, coverage={fmt(r['coverage'])}"
        )
        for metric, key, criterion, threshold, greater in (
            ("Precision", "precision", "> 0,90", 0.90, True),
            ("Recall", "recall", "> 0,85", 0.85, True),
            ("F1", "f1", "> 0,87", 0.87, True),
            ("FPR", "fpr", "< 5%", 0.05, False),
        ):
            row_no += 1
            note = counts if metric == "Precision" else f"Bootstrap F1 95% CI {r['ci']}" if metric == "F1" else ""
            lines.append(
                f"| {row_no} | {label} | {metric} | {criterion} | "
                f"{fmt(r[key])} | {r['n']} | {check(r[key], threshold, greater)} | {note} |"
            )

    dd = live["detection_delay"]
    worm = live["worm"]
    dlq = live["dlq"]
    lines.append(
        f"| 13 | Wykrywanie | Detection Delay | max < 10 s | "
        f"p50 {fmt(dd['p50_ms'], 2)} ms, p95 {fmt(dd['p95_ms'], 2)} ms, "
        f"max {fmt(dd['max_ms'], 2)} ms | {dd['n']} | "
        f"{'Tak' if dd['criterion_met'] else 'Nie'} | "
        f"Ścieżka deterministyczna, bez Kafki, LLM i HitL |"
    )
    lines.append(
        f"| 14 | Integralność | Bramka DLQ `aqi.dlq.v1` | 100% odrzuconych | "
        f"{dlq['rejected']}/{dlq['n']}, false_bypasses={dlq['false_bypasses']} | "
        f"{dlq['n']} | {'Tak' if dlq['false_bypasses'] == 0 else 'Nie'} | "
        f"Scenariusze: {', '.join(dlq['results'])} |"
    )
    lines.append(
        f"| 15 | Integralność | SHA-256 + WORM | 100% zweryfikowanych, "
        f"manipulacja wykryta | {worm['records_verified']}/"
        f"{worm['records_written']}, tamper={worm['tamper_detected']} | "
        f"{worm['records_written']} | "
        f"{'Tak' if worm['tamper_detected'] else 'Nie'} | "
        f"Lokalny append-only JSONL, nie retencja prawna |"
    )
    if hitl is None:
        lines.append(
            "| 24 | HitL | Czas pauza–decyzja | Raportowany odrębnie | "
            "Brak danych | 0 | Brak danych | Pomiar HitL niewykonany |"
        )
        lines.append(
            "| 25 | HitL | Odsetek spraw HitL | Raportowany opisowo | "
            "Brak danych | 0 | Brak danych | Brak mianownika z realnego pomiaru |"
        )
    else:
        ptd = hitl["pause_to_decision"]
        overhead = hitl["resume_overhead"]
        lines.append(
            f"| 24 | HitL | Czas pauza–decyzja | Raportowany odrębnie | "
            f"p50 {fmt(ptd['p50_ms'], 2)} ms, p95 {fmt(ptd['p95_ms'], 2)} ms, "
            f"max {fmt(ptd['max_ms'], 2)} ms | {ptd['n']} | Opisowo | "
            f"Symulowane opóźnienie operatora {hitl['operator_delay_s']} s, "
            f"narzut wznowienia p50 {fmt(overhead['p50_ms'], 2)} ms |"
        )
        lines.append(
            f"| 25 | HitL | Odsetek spraw HitL | Raportowany opisowo | "
            f"{fmt(hitl['hitl_share'])} ({hitl['hitl_eligible_n']}/"
            f"{hitl['corpus_n']}) | {hitl['corpus_n']} | Opisowo | "
            f"Zależy od miksu scenariuszy korpusu |"
        )
    return "\n".join(lines) + "\n"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Tabela rdzenia ewaluacji AQI.")
    parser.add_argument("--offline-report", default="EVALUATION_GROUND_TRUTH.md")
    parser.add_argument(
        "--live-report", default="../docs/evaluation/live-telemetry-report.json"
    )
    parser.add_argument(
        "--hitl-report", default="../docs/evaluation/hitl-report.json"
    )
    parser.add_argument("--out", default="../docs/evaluation/core-metrics-table.md")
    args = parser.parse_args()

    offline_path = Path(args.offline_report)
    live_path = Path(args.live_report)
    offline = parse_offline_report(offline_path.read_text(encoding="utf-8"))
    live = json.loads(live_path.read_text(encoding="utf-8"))
    hitl_path = Path(args.hitl_report)
    hitl = (
        json.loads(hitl_path.read_text(encoding="utf-8"))
        if hitl_path.exists()
        else None
    )

    header = (
        "# Tabela rdzenia ewaluacji\n\n"
        f"- Raport offline: `{offline_path}` SHA-256 `{sha256_file(offline_path)}`\n"
        f"- Raport live: `{live_path}` SHA-256 `{sha256_file(live_path)}`\n"
        f"- Host live: {live['host']}, commit kodu: {live['git_commit']}\n"
        + (
            f"- Raport HitL: `{hitl_path}` SHA-256 `{sha256_file(hitl_path)}`\n"
            if hitl is not None
            else ""
        )
        + "- Ustka nie ma stacji PM10 w rejestrze; podklastra Słupsk–Ustka nie raportujemy.\n\n"
    )
    table = build_table(offline, live, hitl)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(header + table, encoding="utf-8")
    print(header + table)


if __name__ == "__main__":
    main()
