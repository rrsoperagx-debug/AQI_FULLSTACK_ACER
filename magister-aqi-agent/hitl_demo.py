from langgraph.types import Command

from agent import hitl_graph

config = {"configurable": {"thread_id": "aqi-case-slupsk-001"}}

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
print("PAUZA HitL:", paused)

state = hitl_graph.get_state(config)
print("Następny węzeł:", state.next)
print("Checkpoint:", state.config)

resumed = hitl_graph.invoke(
    Command(
        resume={
            "decision": "ESCALATE",
            "operator": "rafal",
            "note": "Brak pomiaru PM10; sprawdzić stację i źródło danych.",
        }
    ),
    config=config,
)
print("PO DECYZJI:", resumed)
