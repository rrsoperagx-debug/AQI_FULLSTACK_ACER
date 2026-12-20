from gios_schedule import load_state, save_state, should_publish


def test_should_publish_new_measurement():
    measurement = {"Data": "2026-12-19 16:00:00", "Wartość": 24.5}
    assert should_publish(measurement, {}) is True
    assert should_publish(
        measurement,
        {"last_measurement_time": "2026-12-19 15:00:00"},
    ) is True


def test_should_not_publish_same_measurement_twice():
    measurement = {"Data": "2026-12-19 16:00:00", "Wartość": 24.5}
    assert should_publish(
        measurement,
        {"last_measurement_time": "2026-12-19 16:00:00"},
    ) is False


def test_state_roundtrip(tmp_path):
    path = tmp_path / "gios-state.json"
    save_state({"last_measurement_time": "2026-12-19 16:00:00"}, path)
    assert load_state(path)["last_measurement_time"] == "2026-12-19 16:00:00"
