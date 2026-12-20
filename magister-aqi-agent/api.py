"""HTTP facade for a simulation-only AQI detection preview."""

import os
import uuid
from datetime import UTC, datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from agent import validate_pm10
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
    description="Simulation-only HTTP preview for the deterministic AQI pre-check.",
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