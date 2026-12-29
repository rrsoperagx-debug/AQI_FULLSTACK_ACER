from hitl_eval import run_evaluation


def test_hitl_evaluation_small_run():
    report = run_evaluation(10, operator_delay_s=0.01)
    assert report["is_simulation"] is True
    assert report["corpus_n"] == 10
    assert report["hitl_eligible_n"] == 6
    assert report["hitl_share"] == 0.6
    assert report["pause_to_decision"]["n"] == 6
    assert report["resume_overhead"]["n"] == 6
    assert report["decisions"] == {"ESCALATE": 6}
