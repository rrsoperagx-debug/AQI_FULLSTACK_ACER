from agent import build_hitl_graph
from consumer import process_event
from producer import make_event


def test_kafka_event_pauses_in_sqlite_hitl(tmp_path):
    event = make_event()
    graph = build_hitl_graph(str(tmp_path / "checkpoints.sqlite"))

    result = process_event(event, graph)

    assert result["classification"] == "MISSING_MEASUREMENT"
    assert "__interrupt__" in result
    config = {"configurable": {"thread_id": event["event_id"]}}
    assert graph.get_state(config).next == ("hitl_review",)
