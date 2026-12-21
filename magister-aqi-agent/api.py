"""HTTP facade for AQI detection preview and read-only GIOŚ measurements."""

import os
import uuid
from datetime import UTC, datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from agent import validate_pm10
from gios_adapter import (
    CITY,
    STATION_CODE,
    STATION_ID,
    fetch_measurements,
    fetch_neighbour_measurements,
    latest_measurement,
    neighbour_median,
    neighbour_status,
    neighbour_values_for_time,
    parse_gios_time,
)
from schemas import validate_event


def _cors_origins() -> list[str]:
    configured = os.environ.get("AQI_CORS_ORIGINS")
    if configured is None:
        return [
            "http://localhost:3000",
            "http://localhost:4200",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:4200",
        ]
    return [origin.strip().rstrip("/") for origin in configured.split(",") if origin.strip()]


app = FastAPI(
    title="Magister AQI Agent API",
    version="0.1.0",
    description="Deterministic AQI preview and read-only GIOŚ PM10 measurements.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Accept", "Content-Type"],
)


class DetectionPreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    station_id: str = Field(min_length=1, max_length=128)
    city: str = Field(min_length=1, max_length=80)
    pm10_ug_m3: float | None = Field(ge=0, allow_inf_nan=False)
    neighbour_count: int = Field(ge=0, le=10_000)
    is_simulation: Literal[True]


class DetectionPreviewResponse(BaseModel):
    station_id: str
    classification: Literal[
        "MISSING_MEASUREMENT", "UNKNOWN", "STATISTICAL_CHECK_REQUIRED"
    ]
    neighbour_status: Literal["OK", "UNKNOWN"]
    neighbour_count: int
    pm10_ug_m3: float | None
    detected_at: str
    is_simulation: Literal[True]
    preview_only: Literal[True]


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    """Report API process health only; does not assert Kafka or DB readiness."""
    return {
        "status": "ok",
        "service": "magister-aqi-agent-api",
        "classification": "deterministic",
    }


@app.post(
    "/api/v1/detections/preview",
    response_model=DetectionPreviewResponse,
)
def preview_detection(
    request: DetectionPreviewRequest,
) -> DetectionPreviewResponse:
    """Validate schemas/v1 and run a non-persistent, simulation-only pre-check."""
    now = datetime.now(UTC).isoformat()
    neighbour_status = "OK" if request.neighbour_count >= 2 else "UNKNOWN"
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "aqi.ingest.raw",
        "schema_version": "v1",
        "occurred_at": now,
        "ingested_at": now,
        "correlation_id": str(uuid.uuid4()),
        "source_id": "aqi-frontend-preview",
        "station_id": request.station_id,
        "city": request.city,
        "is_simulation": True,
        "payload": {
            "pm10_ug_m3": request.pm10_ug_m3,
            "neighbour_status": neighbour_status,
            "is_simulation": True,
        },
    }

    try:
        validate_event(event)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Niezgodność kontraktu schemas/v1") from exc

    result = validate_pm10(
        {
            "station_id": request.station_id,
            "pm10_ug_m3": request.pm10_ug_m3,
            "neighbour_status": neighbour_status,
        }
    )
    return DetectionPreviewResponse(
        station_id=request.station_id,
        classification=result["classification"],
        neighbour_status=neighbour_status,
        neighbour_count=request.neighbour_count,
        pm10_ug_m3=request.pm10_ug_m3,
        detected_at=result["detected_at"],
        is_simulation=True,
        preview_only=True,
    )

class LatestMeasurementResponse(BaseModel):
    station_id: str
    station_numeric_id: int
    city: str
    source: Literal["GIOŚ"]
    parameter: Literal["PM10"]
    unit: Literal["µg/m³"]
    averaging_period: Literal["1h"]
    measured_at: str
    fetched_at: str
    pm10_ug_m3: float | None
    neighbour_status: Literal["OK", "UNKNOWN"]
    neighbour_count: int
    neighbour_median_pm10_ug_m3: float | None
    neighbour_values_pm10_ug_m3: dict[str, float]
    classification: Literal[
        "MISSING_MEASUREMENT", "UNKNOWN", "STATISTICAL_CHECK_REQUIRED"
    ]
    is_simulation: Literal[False]
    read_only: Literal[True]


@app.get(
    "/api/v1/measurements/latest",
    response_model=LatestMeasurementResponse,
)
def latest_measurement_endpoint() -> LatestMeasurementResponse:
    """Return the latest real GIOŚ PM10 slot without publishing or storing it."""
    try:
        measurement = latest_measurement(fetch_measurements())
        neighbour_measurements = fetch_neighbour_measurements()
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Nie udało się pobrać rzeczywistego pomiaru PM10 z GIOŚ",
        ) from exc

    measurement_time = measurement["Data"]
    values = neighbour_values_for_time(measurement_time, neighbour_measurements)
    status = neighbour_status(values)
    pm10 = measurement.get("Wartość")
    result = validate_pm10(
        {
            "station_id": STATION_CODE,
            "pm10_ug_m3": pm10,
            "neighbour_status": status,
        }
    )
    return LatestMeasurementResponse(
        station_id=STATION_CODE,
        station_numeric_id=STATION_ID,
        city=CITY,
        source="GIOŚ",
        parameter="PM10",
        unit="µg/m³",
        averaging_period="1h",
        measured_at=parse_gios_time(measurement_time).isoformat(),
        fetched_at=datetime.now(UTC).isoformat(),
        pm10_ug_m3=pm10,
        neighbour_status=status,
        neighbour_count=len(values),
        neighbour_median_pm10_ug_m3=neighbour_median(values),
        neighbour_values_pm10_ug_m3=values,
        classification=result["classification"],
        is_simulation=False,
        read_only=True,
    )
