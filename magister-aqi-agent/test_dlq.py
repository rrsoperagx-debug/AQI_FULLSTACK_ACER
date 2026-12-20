import copy
import json

from agent import build_hitl_graph
from consumer import handle_message
from dlq import build_dlq_event
from producer import make_event
from schemas import validate_event


class FakeMessage:
    def __init__(self, value: bytes):
        self._value = value

    def value(self):
        return self._value

    def topic(self):
        return "aqi.ingest.raw.v1"

    def partition(self):
        return 0

    def offset(self):
        return 123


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
        return 999


def test_build_dlq_event_matches_schema():
    event = build_dlq_event(
        original_topic="aqi.ingest.raw.v1",
        original_partition=0,
        original_offset=123,
        consumer_group="magister-aqi-agent-v1",
        error_code="INVALID_SIGNATURE",
        station_id="SLUPSK-001",
        city="Słupsk",
    )
    validate_event(event)
    assert event["payload"]["error_code"] == "INVALID_SIGNATURE"


def test_invalid_json_goes_to_dlq(tmp_path):
    graph = build_hitl_graph(str(tmp_path / "checkpoints.sqlite"))
    producer = FakeProducer()
    result = handle_message(FakeMessage(b"to-nie-jest-json"), graph, producer)
    assert result["status"] == "DLQ"
    assert result["error_code"] == "INVALID_JSON"
    assert producer.messages[0][0] == "aqi.dlq.v1"


def test_tampered_event_goes_to_dlq(tmp_path):
    event = make_event()
    tampered = copy.deepcopy(event)
    tampered["city"] = "Gdańsk"
    graph = build_hitl_graph(str(tmp_path / "checkpoints.sqlite"))
    producer = FakeProducer()
    message = FakeMessage(json.dumps(tampered).encode("utf-8"))
    result = handle_message(message, graph, producer)
    assert result["status"] == "DLQ"
    assert result["error_code"] == "INVALID_SIGNATURE"
    assert producer.messages[0][0] == "aqi.dlq.v1"
