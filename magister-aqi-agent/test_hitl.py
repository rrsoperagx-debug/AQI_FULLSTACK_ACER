from langgraph.types import Command

from agent import hitl_graph


def test_hitl_pauses_and_resumes_with_operator_decision():
    config = {"configurable": {"thread_id": "test-hitl-001"}}
    paused = hitl_graph.invoke(
        {
            "station_id": "SLUPSK-001",
            "pm10_ug_m3": None,
            "neighbour_status": "UNKNOWN",
            "classification": "",
            "use_llm": False,
            "llm_description": "",
            "hitl_decision": "",
            "hitl_operator": "",
            "hitl_note": "",
        },
        config=config,
    )
    assert "__interrupt__" in paused
    assert hitl_graph.get_state(config).next == ("hitl_review",)

    resumed = hitl_graph.invoke(
        Command(
            resume={
                "decision": "ESCALATE",
                "operator": "rafal",
                "note": "Sprawdzić stację.",
            }
        ),
        config=config,
    )
    assert resumed["classification"] == "MISSING_MEASUREMENT"
    assert resumed["hitl_decision"] == "ESCALATE"
    assert resumed["hitl_operator"] == "rafal"
