from eval_core_metrics import build_table, parse_offline_report

OFFLINE = """
| Wariant | TP | FP | TN | FN | UNKNOWN | Precision | Recall | F1 | FPR | Coverage | Bootstrap F1 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| L1, próg 50 | 146 | 48 | 32 | 13 | 0 | 0.753 | 0.918 | 0.827 | 0.600 | 1.000 | 0.784–0.869 |
| L1+L2, próg 50 | 93 | 6 | 74 | 25 | 41 | 0.939 | 0.788 | 0.857 | 0.075 | 0.828 | 0.806–0.902 |
| L1+L2+odchylenie | 112 | 6 | 74 | 6 | 41 | 0.949 | 0.949 | 0.949 | 0.075 | 0.828 | 0.917–0.975 |
"""

LIVE = {
    "detection_delay": {
        "n": 100,
        "p50_ms": 1.92,
        "p95_ms": 2.48,
        "max_ms": 2.82,
        "criterion_met": True,
    },
    "worm": {"records_written": 100, "records_verified": 100, "tamper_detected": True},
    "dlq": {"n": 6, "rejected": 6, "false_bypasses": 0, "results": {"INVALID_JSON": "INVALID_JSON"}},
}


def test_parse_offline_report():
    offline = parse_offline_report(OFFLINE)
    assert offline["L1"]["fpr"] == 0.600
    assert offline["L1+L2"]["tp"] == 93
    assert offline["L1+L2+odchylenie"]["f1"] == 0.949
    assert offline["L1"]["n"] == 239


def test_build_table_has_no_ustka_and_hitl_missing():
    table = build_table(parse_offline_report(OFFLINE), LIVE)
    assert "Ustka" not in table
    assert "aqi.dlq.v1" in table
    assert table.count("Brak danych") >= 2
    assert "0,949" in table
