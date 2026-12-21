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
    PROJECT_COVERAGE_GAPS,
    PROJECT_PM10_STATIONS,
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
        "MISSING_MEASUREMENT", "UNKNOWN", "STATISTICAL_CHECK_REQUIRED", "VALID"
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
        "MISSING_MEASUREMENT", "UNKNOWN", "STATISTICAL_CHECK_REQUIRED", "VALID"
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
            "neighbour_median_pm10_ug_m3": neighbour_median(values),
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


class StationResponse(BaseModel):
    station_id: str
    station_numeric_id: int
    city: str
    name: str
    sensor_id: int
    source: Literal["GIOŚ"]
    parameter: Literal["PM10"]
    unit: Literal["µg/m³"]
    averaging_period: Literal["1h"]


class CoverageGapResponse(BaseModel):
    city: str
    station_numeric_id: int | None
    station_id: str | None
    name: str | None
    reason: str


class StationsResponse(BaseModel):
    source: Literal["GIOŚ"]
    parameter: Literal["PM10"]
    unit: Literal["µg/m³"]
    averaging_period: Literal["1h"]
    stations: list[StationResponse]
    coverage_gaps: list[CoverageGapResponse]
    read_only: Literal[True]


class StationLatestMeasurementResponse(BaseModel):
    station_id: str
    station_numeric_id: int
    city: str
    name: str
    sensor_id: int
    data_status: Literal["AVAILABLE", "MISSING", "ERROR"]
    measured_at: str | None
    pm10_ug_m3: float | None
    neighbour_status: Literal["OK", "UNKNOWN"]
    neighbour_count: int
    neighbour_median_pm10_ug_m3: float | None
    classification: Literal[
        "MISSING_MEASUREMENT", "UNKNOWN", "STATISTICAL_CHECK_REQUIRED", "VALID"
    ] | None
    error: str | None


class LatestMeasurementsResponse(BaseModel):
    source: Literal["GIOŚ"]
    parameter: Literal["PM10"]
    unit: Literal["µg/m³"]
    averaging_period: Literal["1h"]
    fetched_at: str
    common_measured_at: str | None
    stations: list[StationLatestMeasurementResponse]
    coverage_gaps: list[CoverageGapResponse]
    is_simulation: Literal[False]
    read_only: Literal[True]


@app.get("/api/v1/stations", response_model=StationsResponse)
def stations_endpoint() -> StationsResponse:
    """Return the verified GIOŚ PM10 station registry and coverage gaps."""
    return StationsResponse(
        source="GIOŚ",
        parameter="PM10",
        unit="µg/m³",
        averaging_period="1h",
        stations=[
            StationResponse(
                station_id=station["station_id"],
                station_numeric_id=station["station_numeric_id"],
                city=station["city"],
                name=station["name"],
                sensor_id=station["sensor_id"],
                source="GIOŚ",
                parameter="PM10",
                unit="µg/m³",
                averaging_period="1h",
            )
            for station in PROJECT_PM10_STATIONS
        ],
        coverage_gaps=[
            CoverageGapResponse(**gap) for gap in PROJECT_COVERAGE_GAPS
        ],
        read_only=True,
    )


@app.get(
    "/api/v1/measurements/latest/all",
    response_model=LatestMeasurementsResponse,
)
def latest_measurements_endpoint() -> LatestMeasurementsResponse:
    """Return latest real PM10 slots for all project stations, read-only."""
    series: dict[str, dict[str, dict]] = {}
    errors: dict[str, str] = {}
    for station in PROJECT_PM10_STATIONS:
        try:
            measurements = fetch_measurements(
                sensor_id=station["sensor_id"], size=20
            )
            series[station["station_id"]] = {
                measurement["Data"]: measurement
                for measurement in measurements
                if measurement.get("Data")
            }
        except Exception:
            errors[station["station_id"]] = (
                "Nie udało się pobrać pomiaru PM10 z GIOŚ"
            )

    candidate_times = sorted(
        {
            measurement_time
            for station_series in series.values()
            for measurement_time in station_series
        },
        reverse=True,
    )
    common_time = None
    for candidate_time in candidate_times:
        available_count = sum(
            1
            for station_series in series.values()
            if station_series.get(candidate_time, {}).get("Wartość")
            is not None
        )
        if available_count >= 3:
            common_time = candidate_time
            break
    if common_time is None and candidate_times:
        common_time = candidate_times[0]

    fetched = {
        station_id: station_series.get(
            common_time,
            {"Data": common_time, "Wartość": None},
        )
        for station_id, station_series in series.items()
    } if common_time is not None else {}

    results: list[StationLatestMeasurementResponse] = []
    for station in PROJECT_PM10_STATIONS:
        station_id = station["station_id"]
        if station_id in errors:
            results.append(
                StationLatestMeasurementResponse(
                    station_id=station_id,
                    station_numeric_id=station["station_numeric_id"],
                    city=station["city"],
                    name=station["name"],
                    sensor_id=station["sensor_id"],
                    data_status="ERROR",
                    measured_at=None,
                    pm10_ug_m3=None,
                    neighbour_status="UNKNOWN",
                    neighbour_count=0,
                    neighbour_median_pm10_ug_m3=None,
                    classification=None,
                    error=errors[station_id],
                )
            )
            continue

        measurement = fetched[station_id]
        measurement_time = measurement["Data"]
        values = {
            other_id: float(other_measurement["Wartość"])
            for other_id, other_measurement in fetched.items()
            if other_id != station_id
            and other_measurement.get("Data") == measurement_time
            and other_measurement.get("Wartość") is not None
        }
        status = neighbour_status(values)
        pm10 = measurement.get("Wartość")
        result = validate_pm10(
            {
                "station_id": station_id,
                "pm10_ug_m3": pm10,
                "neighbour_status": status,
                "neighbour_median_pm10_ug_m3": neighbour_median(values),
            }
        )
        results.append(
            StationLatestMeasurementResponse(
                station_id=station_id,
                station_numeric_id=station["station_numeric_id"],
                city=station["city"],
                name=station["name"],
                sensor_id=station["sensor_id"],
                data_status="AVAILABLE" if pm10 is not None else "MISSING",
                measured_at=parse_gios_time(measurement_time).isoformat(),
                pm10_ug_m3=pm10,
                neighbour_status=status,
                neighbour_count=len(values),
                neighbour_median_pm10_ug_m3=neighbour_median(values),
                classification=result["classification"],
                error=None,
            )
        )

    return LatestMeasurementsResponse(
        source="GIOŚ",
        parameter="PM10",
        unit="µg/m³",
        averaging_period="1h",
        fetched_at=datetime.now(UTC).isoformat(),
        common_measured_at=(
            parse_gios_time(common_time).isoformat()
            if common_time is not None
            else None
        ),
        stations=results,
        coverage_gaps=[
            CoverageGapResponse(**gap) for gap in PROJECT_COVERAGE_GAPS
        ],
        is_simulation=False,
        read_only=True,
    )
