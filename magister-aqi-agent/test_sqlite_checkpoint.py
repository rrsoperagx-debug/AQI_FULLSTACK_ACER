from langgraph.types import Command

from agent import build_hitl_graph


def test_sqlite_checkpoint_survives_new_graph_instance(tmp_path):
    db_path = str(tmp_path / "checkpoints.sqlite")
    config = {"configurable": {"thread_id": "test-sqlite-hitl-001"}}

    first_graph = build_hitl_graph(db_path)
    paused = first_graph.invoke(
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

    second_graph = build_hitl_graph(db_path)
    assert second_graph.get_state(config).next == ("hitl_review",)

    resumed = second_graph.invoke(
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
