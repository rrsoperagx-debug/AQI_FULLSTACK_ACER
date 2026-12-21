import sqlite3
from datetime import UTC, datetime
from typing import TypedDict

from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt


class AqiState(TypedDict, total=False):
    station_id: str
    pm10_ug_m3: float | None
    neighbour_status: str
    neighbour_median_pm10_ug_m3: float | None
    classification: str
    use_llm: bool
    llm_description: str
    hitl_decision: str
    hitl_operator: str
    hitl_note: str
    event_id: str
    correlation_id: str
    city: str
    is_simulation: bool
    detected_at: str


llm = ChatOllama(
    model="qwen3.5:9b",
    temperature=0,
    reasoning=False,
    num_ctx=8192,
)


PM10_ABSOLUTE_THRESHOLD_UG_M3 = 50.0
PM10_DEVIATION_THRESHOLD_UG_M3 = 15.0


def validate_pm10(state: AqiState) -> AqiState:
    state = {**state, "detected_at": datetime.now(UTC).isoformat()}
    pm10 = state.get("pm10_ug_m3")
    if pm10 is None:
        return {**state, "classification": "MISSING_MEASUREMENT"}
    if state.get("neighbour_status") == "UNKNOWN":
        return {**state, "classification": "UNKNOWN"}

    neighbour_median = state.get("neighbour_median_pm10_ug_m3")
    if neighbour_median is None:
        return {**state, "classification": "STATISTICAL_CHECK_REQUIRED"}

    deviation = pm10 - neighbour_median
    isolated_high = (
        pm10 > PM10_ABSOLUTE_THRESHOLD_UG_M3
        and neighbour_median <= PM10_ABSOLUTE_THRESHOLD_UG_M3
    )
    if deviation >= PM10_DEVIATION_THRESHOLD_UG_M3 or isolated_high:
        return {**state, "classification": "STATISTICAL_CHECK_REQUIRED"}
    return {**state, "classification": "VALID"}


def describe_incident(state: AqiState) -> AqiState:
    if not state.get("use_llm", False):
        return {**state, "llm_description": "LLM wyłączony w tym uruchomieniu."}

    prompt = (
        "Opisz po polsku jednym zdaniem incydent jakości powietrza. "
        "Nie zmieniaj klasyfikacji i nie nazywaj anomalii atakiem. "
        f"Stacja: {state.get('station_id')}; "
        f"PM10: {state.get('pm10_ug_m3')}; "
        f"sąsiedzi: {state.get('neighbour_status')}; "
        f"klasyfikacja: {state.get('classification')}."
    )
    response = llm.invoke(prompt)
    return {**state, "llm_description": str(response.content).strip()}


def route_after_description(state: AqiState) -> str:
    if state.get("classification") in {
        "MISSING_MEASUREMENT",
        "UNKNOWN",
        "STATISTICAL_CHECK_REQUIRED",
    }:
        return "hitl_review"
    return END


def hitl_review(state: AqiState) -> AqiState:
    decision = interrupt(
        {
            "type": "hitl_decision_required",
            "station_id": state.get("station_id"),
            "classification": state.get("classification"),
            "llm_description": state.get("llm_description"),
            "allowed_decisions": ["APPROVE", "REJECT", "ESCALATE"],
        }
    )
    if not isinstance(decision, dict):
        decision = {"decision": str(decision)}
    return {
        **state,
        "hitl_decision": str(decision.get("decision", "ESCALATE")),
        "hitl_operator": str(decision.get("operator", "unknown")),
        "hitl_note": str(decision.get("note", "")),
    }


builder = StateGraph(AqiState)
builder.add_node("validate_pm10", validate_pm10)
builder.add_node("describe_incident", describe_incident)
builder.add_node("hitl_review", hitl_review)
builder.add_edge(START, "validate_pm10")
builder.add_edge("validate_pm10", "describe_incident")
builder.add_conditional_edges(
    "describe_incident",
    route_after_description,
    {"hitl_review": "hitl_review", END: END},
)
builder.add_edge("hitl_review", END)

graph = builder.compile()
hitl_graph = builder.compile(checkpointer=MemorySaver())


def build_hitl_graph(db_path: str = "checkpoints.sqlite"):
    """Buduje graf HitL z trwałym checkpointem SQLite."""
    conn = sqlite3.connect(db_path, check_same_thread=False)
    checkpointer = SqliteSaver(conn)
    checkpointer.setup()
    return builder.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    result = graph.invoke(
        {
            "station_id": "SLUPSK-001",
            "pm10_ug_m3": None,
            "neighbour_status": "UNKNOWN",
            "classification": "",
            "use_llm": True,
            "llm_description": "",
            "hitl_decision": "",
            "hitl_operator": "",
            "hitl_note": "",
        }
    )
    print(result)
