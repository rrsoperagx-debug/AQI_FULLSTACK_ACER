import os
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

from schemas import validate_event


def load_database_url() -> str:
    """Czyta DATABASE_URL ze środowiska albo z secrets/timescale.env."""
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    env_path = Path("secrets/timescale.env")
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("DATABASE_URL="):
                return line.split("=", 1)[1]
    raise ValueError("Brak DATABASE_URL w środowisku i secrets/timescale.env")


def connect(database_url: str | None = None):
    return psycopg.connect(database_url or load_database_url(), row_factory=dict_row)


def init_storage(conn) -> None:
    """Tworzy rozszerzenie TimescaleDB i hypertabelę zatwierdzonych pomiarów."""
    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS approved_measurements (
                approved_at TIMESTAMPTZ NOT NULL,
                event_id UUID NOT NULL,
                case_id TEXT NOT NULL,
                correlation_id UUID NOT NULL,
                station_id TEXT NOT NULL,
                city TEXT NOT NULL,
                pm10_ug_m3 DOUBLE PRECISION NOT NULL CHECK (pm10_ug_m3 >= 0),
                neighbour_status TEXT NOT NULL,
                classification TEXT NOT NULL,
                approved_by TEXT NOT NULL,
                is_simulation BOOLEAN NOT NULL,
                payload_sha256 TEXT NOT NULL,
                PRIMARY KEY (approved_at, event_id)
            )
            """
        )
        cur.execute(
            """
            SELECT create_hypertable(
                'approved_measurements',
                by_range('approved_at', INTERVAL '7 days'),
                if_not_exists => TRUE
            )
            """
        )
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS approved_measurements_station_time_idx
            ON approved_measurements (station_id, approved_at DESC)
            """
        )
    conn.commit()


def publication_row(event: dict[str, Any]) -> dict[str, Any]:
    """Zamienia zdarzenie publikacji na wiersz hypertabeli."""
    validate_event(event)
    if event["event_type"] != "aqi.publication.approved":
        raise ValueError("Do TimescaleDB trafiają tylko zatwierdzone publikacje AQI")
    payload = event["payload"]
    return {
        "approved_at": payload["approved_at"],
        "event_id": event["event_id"],
        "case_id": payload["case_id"],
        "correlation_id": event["correlation_id"],
        "station_id": event["station_id"],
        "city": event["city"],
        "pm10_ug_m3": payload["pm10_ug_m3"],
        "neighbour_status": payload["neighbour_status"],
        "classification": payload["classification"],
        "approved_by": payload["approved_by"],
        "is_simulation": payload["is_simulation"],
        "payload_sha256": event["integrity"]["payload_sha256"],
    }


def save_approved_measurement(conn, event: dict[str, Any]) -> bool:
    """Zapisuje zatwierdzony pomiar idempotentnie po event_id."""
    row = publication_row(event)
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO approved_measurements (
                approved_at, event_id, case_id, correlation_id,
                station_id, city, pm10_ug_m3, neighbour_status,
                classification, approved_by, is_simulation, payload_sha256
            ) VALUES (
                %(approved_at)s, %(event_id)s, %(case_id)s, %(correlation_id)s,
                %(station_id)s, %(city)s, %(pm10_ug_m3)s, %(neighbour_status)s,
                %(classification)s, %(approved_by)s, %(is_simulation)s,
                %(payload_sha256)s
            )
            ON CONFLICT (approved_at, event_id) DO NOTHING
            """,
            row,
        )
        inserted = cur.rowcount == 1
    conn.commit()
    return inserted
