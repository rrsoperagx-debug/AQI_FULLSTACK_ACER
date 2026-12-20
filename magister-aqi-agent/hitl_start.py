from agent import build_hitl_graph

config = {"configurable": {"thread_id": "aqi-case-slupsk-sqlite-001"}}
graph = build_hitl_graph("checkpoints.sqlite")

paused = graph.invoke(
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
print("PAUZA HitL zapisana w SQLite:", paused)
print("Następny węzeł:", graph.get_state(config).next)
print("Checkpoint:", graph.get_state(config).config)
