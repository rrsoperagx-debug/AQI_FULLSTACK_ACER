import { environment } from '../environments/environment';

export type AqiPreviewClassification =
  | 'MISSING_MEASUREMENT'
  | 'UNKNOWN'
  | 'STATISTICAL_CHECK_REQUIRED'
  | 'VALID';

export interface AqiDetectionPreviewRequest {
  station_id: string;
  city: string;
  pm10_ug_m3: number | null;
  neighbour_count: number;
  is_simulation: true;
}

export interface AqiDetectionPreviewResponse {
  station_id: string;
  classification: AqiPreviewClassification;
  neighbour_status: 'OK' | 'UNKNOWN';
  neighbour_count: number;
  pm10_ug_m3: number | null;
  detected_at: string;
  is_simulation: true;
  preview_only: true;
}

const API_BASE_URL = environment.aqiApiBaseUrl.replace(/\/+$/, '');

export async function previewAqiDetection(
  payload: AqiDetectionPreviewRequest
): Promise<AqiDetectionPreviewResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/detections/preview`, {
    method: 'POST',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
    },
    credentials: 'omit',
    body: JSON.stringify(payload),
  });

  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail =
      typeof body === 'object' && body !== null && 'detail' in body &&
      typeof body.detail === 'string'
        ? body.detail
        : `Błąd API HTTP ${response.status}`;
    throw new Error(detail);
  }

  return body as AqiDetectionPreviewResponse;
}
export interface AqiLatestMeasurementResponse {
  station_id: string;
  station_numeric_id: number;
  city: string;
  source: 'GIOŚ';
  parameter: 'PM10';
  unit: 'µg/m³';
  averaging_period: '1h';
  measured_at: string;
  fetched_at: string;
  pm10_ug_m3: number | null;
  neighbour_status: 'OK' | 'UNKNOWN';
  neighbour_count: number;
  neighbour_median_pm10_ug_m3: number | null;
  neighbour_values_pm10_ug_m3: Record<string, number>;
  classification: AqiPreviewClassification;
  is_simulation: false;
  read_only: true;
}

export async function fetchLatestAqiMeasurement(): Promise<AqiLatestMeasurementResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/measurements/latest`, {
    method: 'GET',
    headers: {
      Accept: 'application/json',
    },
    credentials: 'omit',
  });

  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail =
      typeof body === 'object' && body !== null && 'detail' in body &&
      typeof body.detail === 'string'
        ? body.detail
        : `Błąd API HTTP ${response.status}`;
    throw new Error(detail);
  }

  return body as AqiLatestMeasurementResponse;
}

export interface AqiCoverageGap {
  city: string;
  station_numeric_id: number | null;
  station_id: string | null;
  name: string | null;
  reason: string;
}

export interface AqiStationLatestMeasurement {
  station_id: string;
  station_numeric_id: number;
  city: string;
  name: string;
  sensor_id: number;
  data_status: 'AVAILABLE' | 'MISSING' | 'ERROR';
  measured_at: string | null;
  pm10_ug_m3: number | null;
  neighbour_status: 'OK' | 'UNKNOWN';
  neighbour_count: number;
  neighbour_median_pm10_ug_m3: number | null;
  classification: AqiPreviewClassification | null;
  error: string | null;
}

export interface AqiLatestMeasurementsResponse {
  source: 'GIOŚ';
  parameter: 'PM10';
  unit: 'µg/m³';
  averaging_period: '1h';
  fetched_at: string;
  common_measured_at: string | null;
  stations: AqiStationLatestMeasurement[];
  coverage_gaps: AqiCoverageGap[];
  is_simulation: false;
  read_only: true;
}

export async function fetchLatestAqiMeasurements(): Promise<AqiLatestMeasurementsResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/measurements/latest/all`, {
    method: 'GET',
    headers: {
      Accept: 'application/json',
    },
    credentials: 'omit',
  });

  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail =
      typeof body === 'object' && body !== null && 'detail' in body &&
      typeof body.detail === 'string'
        ? body.detail
        : `Błąd API HTTP ${response.status}`;
    throw new Error(detail);
  }

  return body as AqiLatestMeasurementsResponse;
}
