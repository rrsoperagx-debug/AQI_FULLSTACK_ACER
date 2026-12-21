from gios_adapter import (
    build_gios_event,
    latest_available_measurement,
    latest_measurement,
    parse_gios_time,
)


def measurements():
    return [
        {
            "Kod stanowiska": "PmSlupKniazi-PM10-1g",
            "Data": "2026-12-19 17:00:00",
            "Wartość": None,
        },
        {
            "Kod stanowiska": "PmSlupKniazi-PM10-1g",
            "Data": "2026-12-19 16:00:00",
            "Wartość": 24.5,
        },
    ]


def test_latest_measurement_preserves_null():
    assert latest_measurement(measurements())["Wartość"] is None


def test_latest_available_measurement_skips_null_slot():
    measurement = latest_available_measurement(measurements())
    assert measurement["Data"] == "2026-12-19 16:00:00"
    assert measurement["Wartość"] == 24.5


def test_gios_time_is_converted_from_warsaw_to_utc():
    assert parse_gios_time("2026-12-19 16:00:00").isoformat() == (
        "2026-12-19T15:00:00+00:00"
    )


def test_gios_event_is_real_data_not_simulation():
    event = build_gios_event(measurements()[1])
    assert event["station_id"] == "PmSlupKniazi"
    assert event["city"] == "Słupsk"
    assert event["is_simulation"] is False
    assert event["payload"]["pm10_ug_m3"] == 24.5
    assert event["payload"]["neighbour_status"] == "UNKNOWN"
    assert event["integrity"]["signature_ed25519"]


def neighbour_measurements():
    return {
        "PmGdyPorebsk": [
            {"Data": "2026-12-19 16:00:00", "Wartość": 30.0},
        ],
        "PmSopBiPlowc": [
            {"Data": "2026-12-19 16:00:00", "Wartość": 28.0},
        ],
        "PmGdaWyzwole": [
            {"Data": "2026-12-19 16:00:00", "Wartość": None},
        ],
    }


def test_neighbour_values_use_same_measurement_time():
    from gios_adapter import neighbour_median, neighbour_status, neighbour_values_for_time

    values = neighbour_values_for_time(
        "2026-12-19 16:00:00",
        neighbour_measurements(),
    )
    assert values == {"PmGdyPorebsk": 30.0, "PmSopBiPlowc": 28.0}
    assert neighbour_status(values) == "OK"
    assert neighbour_median(values) == 29.0


def test_missing_neighbours_keep_unknown_status():
    from gios_adapter import neighbour_status, neighbour_values_for_time

    values = neighbour_values_for_time(
        "2026-12-19 17:00:00",
        neighbour_measurements(),
    )
    assert values == {}
    assert neighbour_status(values) == "UNKNOWN"


def test_gios_event_uses_neighbour_status_ok_when_correlated():
    event = build_gios_event(measurements()[1], neighbour_measurements())
    assert event["payload"]["neighbour_status"] == "OK"


def test_neighbour_median_rounds_float_artefacts():
    from gios_adapter import neighbour_median

    assert neighbour_median({"a": 23.0, "b": 23.4}) == 23.2
