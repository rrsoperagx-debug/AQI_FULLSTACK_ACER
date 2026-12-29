from live_telemetry_eval import build_corpus, run_evaluation


def test_corpus_is_deterministic_and_balanced():
    corpus = build_corpus(100)
    assert len(corpus) == 100
    assert corpus == build_corpus(100)
    scenarios = {record["scenario"] for record in corpus}
    assert scenarios == {
        "valid",
        "regional_high",
        "isolated_spike",
        "missing",
        "unknown",
    }
    missing = [r for r in corpus if r["scenario"] == "missing"]
    assert all(r["pm10_ug_m3"] is None for r in missing)


def test_live_telemetry_evaluation_small_run():
    report = run_evaluation(10)
    assert report["is_simulation"] is True
    assert report["detection_delay"]["n"] == 10
    assert report["detection_delay"]["criterion_met"] is True
    assert report["worm"]["records_verified"] == 10
    assert report["worm"]["tamper_detected"] is True
    assert report["dlq"]["rejected"] == 6
    assert report["dlq"]["false_bypasses"] == 0
