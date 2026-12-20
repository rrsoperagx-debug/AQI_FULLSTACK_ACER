import json

import pytest

from publication import build_publication_event, publish_approved_data
from schemas import validate_event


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
        return 789


def approved_state():
    return {
        "event_id": "240a45b3-0e18-40be-afd9-6dbbdf5f88dc",
        "correlation_id": "22aefc87-0001-46c6-810c-2351ad47f820",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
        "pm10_ug_m3": 42.5,
        "neighbour_status": "OK",
        "classification": "STATISTICAL_CHECK_REQUIRED",
        "hitl_decision": "APPROVE",
    }


def test_publication_event_matches_schema():
    event = build_publication_event(
        approved_state(),
        case_id="240a45b3-0e18-40be-afd9-6dbbdf5f88dc",
        approved_by="rafal",
    )
    validate_event(event)
    assert event["payload"]["pm10_ug_m3"] == 42.5


def test_publication_requires_approve_decision():
    state = approved_state()
    state["hitl_decision"] = "ESCALATE"
    with pytest.raises(ValueError, match="APPROVE"):
        build_publication_event(state, case_id="case-1", approved_by="rafal")


def test_publication_rejects_missing_pm10():
    state = approved_state()
    state["pm10_ug_m3"] = None
    state["classification"] = "MISSING_MEASUREMENT"
    with pytest.raises(ValueError, match="PM10|MISSING_MEASUREMENT"):
        build_publication_event(state, case_id="case-1", approved_by="rafal")


def test_publish_approved_data_uses_station_key():
    event = build_publication_event(
        approved_state(),
        case_id="240a45b3-0e18-40be-afd9-6dbbdf5f88dc",
        approved_by="rafal",
    )
    producer = FakeProducer()
    publish_approved_data(producer, event)
    topic, key, value = producer.messages[0]
    published = json.loads(value.decode("utf-8"))
    assert topic == "aqi.publication.approved.v1"
    assert key.decode("utf-8") == "SLUPSK-001"
    assert published["event_type"] == "aqi.publication.approved"
