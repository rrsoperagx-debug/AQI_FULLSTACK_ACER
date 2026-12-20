import json

from decision import build_hitl_decision_event, publish_hitl_decision


class FakeProducer:
    def __init__(self):
        self.messages = []

    def produce(self, topic, key, value, callback):
        self.messages.append((topic, key, value))
        callback(None, FakeDeliveredMessage(topic))

    def flush(self, timeout):
        return 0


class FakeDeliveredMessage:
    def __init__(self, topic):
        self._topic = topic

    def topic(self):
        return self._topic

    def partition(self):
        return 0

    def offset(self):
        return 456


def test_publish_hitl_decision_uses_case_id_as_key():
    state = {
        "event_id": "240a45b3-0e18-40be-afd9-6dbbdf5f88dc",
        "correlation_id": "22aefc87-0001-46c6-810c-2351ad47f820",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "detected_at": "2026-12-19T12:22:31+00:00",
    }
    decision_event = build_hitl_decision_event(
        state,
        case_id=state["event_id"],
        decision="ESCALATE",
        operator_id="rafal",
        note="Sprawdzić stację.",
    )
    producer = FakeProducer()

    publish_hitl_decision(producer, decision_event)

    topic, key, value = producer.messages[0]
    published = json.loads(value.decode("utf-8"))
    assert topic == "aqi.hitl.decisions.v1"
    assert key.decode("utf-8") == state["event_id"]
    assert published["event_type"] == "aqi.hitl.decisions"
    assert published["payload"]["decision"] == "ESCALATE"
