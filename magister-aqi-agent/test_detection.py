from detection import DETECTION_TOPIC, build_detection_event, publish_detection_event


def source_event():
    return {
        "event_id": "b69a33b8-5576-4ce9-81fe-5eff99a9292e",
        "correlation_id": "ede6070e-55fe-4f7d-a7c9-e28b99be0ddc",
        "occurred_at": "2026-12-19T12:26:52+00:00",
        "station_id": "SLUPSK-001",
        "city": "Słupsk",
        "is_simulation": True,
    }


def detection_result():
    return {
        "classification": "STATISTICAL_CHECK_REQUIRED",
        "detected_at": "2026-12-19T12:26:53+00:00",
    }


class FakeMessage:
    def topic(self):
        return DETECTION_TOPIC

    def partition(self):
        return 0

    def offset(self):
        return 7


class FakeProducer:
    def __init__(self):
        self.calls = []

    def produce(self, topic, key, value, callback):
        self.calls.append((topic, key, value))
        callback(None, FakeMessage())

    def flush(self, timeout):
        return 0


def test_detection_event_matches_contract():
    event = build_detection_event(source_event(), detection_result())
    assert event["event_type"] == "aqi.detection.events"
    assert event["payload"]["classification"] == "STATISTICAL_CHECK_REQUIRED"
    assert event["payload"]["detection_delay_ms"] == 1000.0
    assert event["payload"]["reason_code"] == "STATISTICAL_VERIFICATION_REQUIRED"
    assert len(event["integrity"]["payload_sha256"]) == 64


def test_publish_detection_uses_station_key():
    event = build_detection_event(source_event(), detection_result())
    producer = FakeProducer()
    delivery = publish_detection_event(producer, event)
    assert delivery == {"topic": DETECTION_TOPIC, "partition": 0, "offset": 7}
    assert producer.calls[0][0] == DETECTION_TOPIC
    assert producer.calls[0][1] == b"SLUPSK-001"
