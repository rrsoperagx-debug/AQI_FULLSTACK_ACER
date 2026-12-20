import argparse

from confluent_kafka import Producer
from langgraph.types import Command

from agent import build_hitl_graph
from decision import build_hitl_decision_event, publish_hitl_decision
from publication import build_publication_event, publish_approved_data
from storage import connect, init_storage, save_approved_measurement
from worm import WormStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Wznawia sprawę HitL z SQLite.")
    parser.add_argument("thread_id", help="thread_id sprawy, równy event_id")
    parser.add_argument(
        "--decision",
        choices=["APPROVE", "REJECT", "ESCALATE"],
        default="ESCALATE",
    )
    parser.add_argument("--operator", default="rafal")
    parser.add_argument(
        "--note",
        default="Brak pomiaru PM10; sprawdzić stację i źródło danych.",
    )
    args = parser.parse_args()

    config = {"configurable": {"thread_id": args.thread_id}}
    graph = build_hitl_graph("checkpoints.sqlite")

    state = graph.get_state(config)
    print("Stan przed decyzją:", state.values)
    print("Następny węzeł:", state.next)
    if state.next != ("hitl_review",):
        raise SystemExit("Sprawa nie czeka na decyzję HitL")

    resumed = graph.invoke(
        Command(
            resume={
                "decision": args.decision,
                "operator": args.operator,
                "note": args.note,
            }
        ),
        config=config,
    )
    print("PO DECYZJI:", resumed)

    decision_event = build_hitl_decision_event(
        resumed,
        case_id=args.thread_id,
        decision=args.decision,
        operator_id=args.operator,
        note=args.note,
    )
    kafka_producer = Producer({"bootstrap.servers": "127.0.0.1:9092"})
    publish_hitl_decision(kafka_producer, decision_event)
    if args.decision == "APPROVE":
        publication_event = build_publication_event(
            resumed,
            case_id=args.thread_id,
            approved_by=args.operator,
        )
        publish_approved_data(kafka_producer, publication_event)
        with connect() as db_conn:
            init_storage(db_conn)
            inserted = save_approved_measurement(db_conn, publication_event)
        print("Zapis TimescaleDB:", "nowy rekord" if inserted else "rekord już istniał")
        print("Zdarzenie publikacji:", publication_event["event_id"])
    else:
        print("Brak publikacji danych: decyzja HitL nie jest APPROVE")
    worm = WormStore("audit-worm.jsonl")
    audit_record = worm.append(
        decision_event,
        action=f"HITL_DECISION_{args.decision}",
        actor_id=args.operator,
    )
    print("Zdarzenie decyzji HitL:", decision_event["event_id"])
    print("Rekord WORM decyzji:", audit_record["payload"]["record_hash"])
    print("Rekordów WORM:", worm.verify())


if __name__ == "__main__":
    main()
