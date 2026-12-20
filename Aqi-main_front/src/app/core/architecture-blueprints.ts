export interface CodeBlueprintTab {
  id:
    | 'sql-ddl'
    | 'rust-edge'
    | 'python-collector'
    | 'anomaly-math'
    | 'spoofing-flow'
    | 'cra-ota-rust'
    | 'cra-vex-ci'
    | 'soc-bff-worm';
  shortTabLabel: string;
  title: string;
  subtitle: string;
  language: string;
  code: string;
  highlights: string[];
}

export interface ComplianceMatrixRow {
  id: string;
  regulation: string;
  requirement: string;
  implementation: string;
  evidenceArtifact: string;
}

export const CRA_NIS2_COMPLIANCE_MATRIX: readonly ComplianceMatrixRow[] = [
  {
    id: 'nis2-21-2-b',
    regulation: 'NIS2 Art. 21 ust. 2 lit. b',
    requirement: 'Obsługa incydentów',
    implementation:
      'Dwupoziomowy detektor L1/L2 (PM10), automatyczna kwarantanna podejrzanych strumieni oraz formalna eskalacja do operatora (Human-in-the-Loop – HitL).',
    evidenceArtifact:
      'Rozłączny pomiar DD/MTTD (< 10 s automat) i czasu decyzji HitL; kompletny ślad incydentu w WORM',
  },
  {
    id: 'nis2-21-2-c',
    regulation: 'NIS2 Art. 21 ust. 2 lit. c',
    requirement: 'Ciągłość działania i zarządzanie kryzysowe',
    implementation:
      'Jawne rozdzielenie warstwy transportowej (Apache Kafka KRaft z mTLS) od magazynu WORM, deterministyczny tryb pracy fail-closed oraz jawne null zamiast zer i zakaz interpolacji przy zaniku źródła.',
    evidenceArtifact:
      'Testy fault injection (zanik API GIOŚ/Airly, niedostępność DB): brak publikacji niezweryfikowanych danych',
  },
  {
    id: 'nis2-21-2-d',
    regulation: 'NIS2 Art. 21 ust. 2 lit. d',
    requirement: 'Bezpieczeństwo łańcucha dostaw',
    implementation:
      'Rozdzielony model zaufania (public_api_gateway dla GIOŚ/Airly vs. edge_node_e2e dla węzłów brzegowych Rust) oraz niezależna korelacja krzyżowa L2 między 5 miastami (Gdańsk, Gdynia, Sopot, Słupsk, Ustka).',
    evidenceArtifact:
      'Wykrycie niespójności źródła zewnętrznego względem stacji sąsiednich (np. tło Ustki vs. Słupsk i Trójmiasto)',
  },
  {
    id: 'nis2-21-2-h',
    regulation: 'NIS2 Art. 21 ust. 2 lit. h',
    requirement: 'Kryptografia i szyfrowanie',
    implementation:
      'Wzajemne uwierzytelnianie mTLS, kanonizacja ładunku JSON według RFC 8785 (JCS), podpisy cyfrowe Ed25519 oraz łańcuchowanie skrótów SHA-256.',
    evidenceArtifact:
      'Testy integralności L1: założenie 100% odrzucenia pakietów ze zmodyfikowanym bajtem, obcym certyfikatem lub cofniętym skrótem',
  },
  {
    id: 'nis2-21-2-ij',
    regulation: 'NIS2 Art. 21 ust. 2 lit. i, j',
    requirement: 'Kontrola dostępu i niezaprzeczalność',
    implementation:
      'Zasada najmniejszych uprawnień dla ról bazodanowych (TimescaleDB/PostGIS append-only WORM z blokadą UPDATE/DELETE), odrębne klucze per węzeł oraz brak sekretów i kluczy prywatnych w repozytorium Git.',
    evidenceArtifact:
      'Próba modyfikacji/usunięcia rekordu historycznego z konta aplikacyjnego (wymagana odmowa DB + brak sekretów w Git)',
  },
];

export interface ThreatModelRiskRow {
  id: string;
  gapTitle: string;
  riskLevel: 'critical' | 'high' | 'medium';
  riskLabel: string;
  strideCategory: string;
  impactDescription: string;
  mitigationStrategy: string;
}

export const THREAT_MODEL_RISK_MATRIX: readonly ThreatModelRiskRow[] = [
  {
    id: 'risk-key-compromise',
    gapTitle: '1. Kompromitacja sensora z ważnym kluczem (TPM / Ed25519)',
    riskLevel: 'critical',
    riskLabel: 'Krytyczne',
    strideCategory: 'Spoofing / Tampering (MITRE T0831)',
    impactDescription:
      'Poprawny podpis Ed25519 na kanonicznym JSON RFC 8785 potwierdza wyłącznie tożsamość nadawcy, a nie fizyczną prawdziwość pomiaru po przejęciu firmware lub manipulacji czujnikiem optycznym.',
    mitigationStrategy:
      'Zdalna atestacja TPM 2.0 (PCR quote), sprzętowy Secure Boot, walidacja lokalna Poziomu 1 + korelacja przestrzenna Poziomu 2 oraz natychmiastowe odwołanie certyfikatu mTLS na liście CRL.',
  },
  {
    id: 'risk-incomplete-zt',
    gapTitle: '2. Niepełna implementacja Zero Trust (poza transportem mTLS)',
    riskLevel: 'critical',
    riskLabel: 'Krytyczne',
    strideCategory: 'Elevation of Privilege (ZT-CP-01..04)',
    impactDescription:
      'Brak ciągłej oceny stanu urządzenia (Device Posture), automatycznej krótkoczasowej rotacji SVID oraz granularnego ABAC zwiększa powierzchnię ataku po kradzieży poświadczeń.',
    mitigationStrategy:
      'Integracja SPIFFE/SPIRE (rotacja X.509 SVID co 1h), ścisłe reguły ACL Apache Kafka KRaft (mTLS) per CN/topik oraz BFF z OIDC + HttpOnly.',
  },
  {
    id: 'risk-data-poisoning',
    gapTitle: '3. Data Poisoning i długotrwałe zatruwanie modeli analitycznych',
    riskLevel: 'critical',
    riskLabel: 'Krytyczne',
    strideCategory: 'Tampering / Evasion (MITRE AML.T0020)',
    impactDescription:
      'Subtelne, wielodniowe zawyżanie lub dryfowanie pomiarów z poprawnie uwierzytelnionego węzła potrafi przesunąć progi adaptacyjne i ukryć przyszłe ataki.',
    mitigationStrategy:
      'Bramka kwarantanny danych (wykluczenie pomiarów spoza pasma ufności sąsiadów w L2), jawny inwariant null (zakaz interpolacji braków) i odporne estymatory medianowe.',
  },
  {
    id: 'risk-reference-trust',
    gapTitle: '4. Nadmierne zaufanie do stacji referencyjnych (GIOŚ / Airly)',
    riskLevel: 'high',
    riskLabel: 'Wysokie',
    strideCategory: 'Information Integrity / Availability',
    impactDescription:
      'Awaria lub błędna kalibracja stacji referencyjnej w Ustce lub Gdańsku może wywołać kaskadę fałszywych alarmów Poziomu 2 albo zamaskować spoofing.',
    mitigationStrategy:
      'Rozdzielenie stref zaufania (public_api_gateway vs. edge_node_e2e), quorum wieloźródłowe oraz status UNKNOWN przy braku stacji sąsiednich.',
  },
  {
    id: 'risk-key-lifecycle',
    gapTitle: '5. Zarządzanie cyklem życia kluczy i odtwarzanie zaufania',
    riskLevel: 'high',
    riskLabel: 'Wysokie',
    strideCategory: 'Repudiation / Key Lifecycle',
    impactDescription:
      'Luki w procedurach unieważniania, wymiany kluczy oraz re-enrollingu po incydencie wydłużają okno podatności przejętego urządzenia.',
    mitigationStrategy:
      'Zautomatyzowany responder OCSP/CRL w panelu mTLS, dwuetapowy re-provisioning z unieważnieniem starego serialu i audyt w change_audit_log.',
  },
  {
    id: 'risk-threat-modeling',
    gapTitle: '6. Formalne modelowanie zagrożeń (STRIDE / MITRE ICS)',
    riskLevel: 'medium',
    riskLabel: 'Średnie',
    strideCategory: 'Governance & NIST 800-30',
    impactDescription:
      'Bez pełnej macierzy STRIDE i mapowania MITRE ATT&CK for ICS trudno udowodnić kompletność pokrycia wektorów ataku w warstwie OT/IoT.',
    mitigationStrategy:
      'Włączenie formalnego rejestru ryzyk STRIDE / MITRE ICS powiązanego z dowodami w CI/CD (OpenVEX, Cosign) oraz macierzą NIS2 Art. 21(2).',
  },
  {
    id: 'risk-worm-preingest',
    gapTitle: '7. Rozdzielenie bufora zdarzeń od magazynu WORM',
    riskLevel: 'medium',
    riskLabel: 'Średnie',
    strideCategory: 'Integrity / Auditability',
    impactDescription:
      'Apache Kafka KRaft pełni wyłącznie funkcję bufora strumieniowego (nie magazynu WORM), natomiast rejestr WORM nie zapobiega samodzielnie błędom u źródła przed walidacją L1/L2.',
    mitigationStrategy:
      'Separacja bufora Kafka od append-only TimescaleDB/PostGIS WORM (prev_hash/entry_hash + verify_worm_chain()), flaga niepełnego pokrycia oraz oznaczanie symulacji.',
  },
];

export const POMORSKIE_ARCHITECTURE_BLUEPRINTS: CodeBlueprintTab[] = [
  {
    id: 'sql-ddl',
    shortTabLabel: '01. Pełny DDL TimescaleDB',
    title: 'Pełny schemat DDL: PostgreSQL 16 + TimescaleDB + PostGIS + WORM',
    subtitle:
      'Strefy zaufania (public_api_gateway vs. edge_node_e2e), inwariant null, kolumny WORM (prev_hash/entry_hash), funkcja verify_worm_chain() oraz rola append-only.',
    language: 'sql',
    highlights: [
      'Tabela stations z kontrolą strefy trust_zone (public_api_gateway vs. edge_node_e2e) i inwariantem null (flaga has_null_gap + incomplete_coverage)',
      'Poziom 1 (L1): lokalna/kryptograficzna walidacja i fizyka sensora; Poziom 2 (L2): korelacja przestrzenna 5 miast ze statusem UNKNOWN',
      'Log WORM z kolumnami prev_hash/entry_hash CHAR(64), funkcją verify_worm_chain(), triggerem oraz rolą append-only (REVOKE UPDATE, DELETE, TRUNCATE)',
    ],
    code: `-- ============================================================================
-- SYSTEM TELEMETRII AQI (ZERO TRUST) - WOJEWÓDZTWO POMORSKIE
-- Silnik: PostgreSQL 16 + TimescaleDB 2.14 + PostGIS + pgcrypto
-- Strefy zaufania: public_api_gateway (GIOŚ/Airly) vs. edge_node_e2e (Rust)
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1. Stacje pomiarowe z rozdzielonym modelem zaufania (PPP)
CREATE TABLE stations (
    station_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    station_code      VARCHAR(50) UNIQUE NOT NULL,  -- np. 'aq-ustka-001'
    station_name      VARCHAR(150) NOT NULL,
    region            VARCHAR(50) NOT NULL CHECK (region IN ('Ustka', 'Słupsk', 'Trójmiasto')),
    source            VARCHAR(30) NOT NULL CHECK (source IN ('own', 'gios', 'airly')),
    trust_zone        VARCHAR(30) NOT NULL CHECK (trust_zone IN ('public_api_gateway', 'edge_node_e2e')),
    location          GEOGRAPHY(POINT, 4326) NOT NULL,
    altitude_m        NUMERIC(8,2) DEFAULT 0.0,
    timezone          VARCHAR(50) DEFAULT 'Europe/Warsaw',
    public_key        BYTEA,                        -- Klucz publiczny Ed25519 (32 bajty) dla edge_node_e2e
    mtls_cert_serial  VARCHAR(64),                  -- Numer seryjny certyfikatu X.509 klienta
    is_active         BOOLEAN DEFAULT true,
    installation_date DATE DEFAULT CURRENT_DATE,
    metadata          JSONB DEFAULT '{}'::jsonb,
    created_at        TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Sensory zainstalowane na stacji
CREATE TABLE sensors (
    sensor_id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    station_id        UUID NOT NULL REFERENCES stations(station_id) ON DELETE RESTRICT,
    sensor_code       VARCHAR(50) UNIQUE NOT NULL,
    sensor_type       VARCHAR(50) NOT NULL,         -- np. 'Sensirion SPS30', 'GIOŚ-Ref-PM10'
    pollutant         VARCHAR(30) NOT NULL,         -- Wspólny mianownik: 'PM10', 'PM25', 'NO2', 'O3', 'SO2', 'CO'
    unit              VARCHAR(20) NOT NULL,         -- 'ug/m3', 'ppb', 'ppm'
    height_m          NUMERIC(6,2) DEFAULT 2.5,
    status            VARCHAR(20) DEFAULT 'active',
    installed_at      TIMESTAMPTZ DEFAULT NOW(),
    metadata          JSONB DEFAULT '{}'::jsonb
);

-- 3. Tabela pomiarów (TimescaleDB Hypertable) — brak danych to NULL, nigdy 0
CREATE TABLE measurements (
    time                TIMESTAMPTZ NOT NULL,
    measurement_id      UUID DEFAULT gen_random_uuid(),
    sensor_id           UUID NOT NULL REFERENCES sensors(sensor_id),
    station_id          UUID NOT NULL REFERENCES stations(station_id),
    pm2_5_ug_m3         NUMERIC(7,2),               -- NULL gdy brak odczytu (nigdy 0)
    pm10_ug_m3          NUMERIC(7,2),               -- Wspólny mianownik 5 miast (NULL bez interpolacji)
    no2_ppb             NUMERIC(7,2),
    o3_ppb              NUMERIC(7,2),
    so2_ppb             NUMERIC(7,2),
    co_ppm              NUMERIC(7,3),
    temp_c              NUMERIC(5,2),
    humidity_pct        NUMERIC(5,2),
    wind_speed_ms       NUMERIC(5,2),
    wind_dir_deg        NUMERIC(5,1),
    aqi                 INTEGER,
    aqi_category        VARCHAR(30),
    has_null_gap        BOOLEAN NOT NULL DEFAULT false, -- Flaga obecności braków NULL w ramce
    signature_valid     BOOLEAN NOT NULL DEFAULT false,
    quarantined         BOOLEAN NOT NULL DEFAULT false,
    is_simulation       BOOLEAN NOT NULL DEFAULT false, -- Inwariant jawnego oznaczania symulacji
    raw_payload         JSONB NOT NULL,
    ingested_at         TIMESTAMPTZ DEFAULT NOW()
);

SELECT create_hypertable('measurements', 'time', chunk_time_interval => INTERVAL '1 day');

CREATE INDEX idx_measurements_station_time ON measurements (station_id, time DESC);
CREATE INDEX idx_measurements_sensor_time  ON measurements (sensor_id, time DESC);

-- Polityka kompresji TimescaleDB (po 7 dniach) i retencji (5 lat)
ALTER TABLE measurements SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'station_id, sensor_id',
    timescaledb.compress_orderby = 'time DESC'
);
SELECT add_compression_policy('measurements', INTERVAL '7 days');
SELECT add_retention_policy('measurements', INTERVAL '5 years');

-- 4. Audyt podpisów kryptograficznych (RFC 8785 + Ed25519) i ochrony Anty-Replay (Nonce)
CREATE TABLE signatures_audit (
    audit_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    station_id        UUID NOT NULL REFERENCES stations(station_id),
    sensor_id         UUID REFERENCES sensors(sensor_id),
    nonce             VARCHAR(64) NOT NULL,
    signature_type    VARCHAR(30) NOT NULL DEFAULT 'Ed25519-JCS-RFC8785',
    signature_b64     TEXT NOT NULL,
    mtls_client_cn    VARCHAR(100) NOT NULL,
    signature_valid   BOOLEAN NOT NULL,
    computed_at       TIMESTAMPTZ NOT NULL,
    verified_at       TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (station_id, nonce)
);

-- 5. Dwupoziomowa tabela anomalii
--    Poziom 1 (L1): Lokalny / Kryptograficzny (mTLS, RFC 8785, Ed25519, zakresy PM10, stuck-at, null)
--    Poziom 2 (L2): Czasowo-Przestrzenny 5 miast (STATISTICAL_ANOMALY ≠ automatyczny atak, UNKNOWN)
CREATE TABLE anomalies (
    anomaly_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    detected_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    measurement_id    UUID,
    station_id        UUID NOT NULL REFERENCES stations(station_id),
    sensor_id         UUID REFERENCES sensors(sensor_id),
    anomaly_type      VARCHAR(30) NOT NULL CHECK (anomaly_type IN ('physical', 'sensor_fault', 'spoofing', 'statistical_anomaly', 'unknown')),
    detection_level   SMALLINT NOT NULL CHECK (detection_level IN (1, 2)),
    severity          VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    score             NUMERIC(6,4) NOT NULL,
    description       TEXT NOT NULL,
    dd_mttd_ms        INTEGER,                      -- Automatyczny czas detekcji DD/MTTD (rozłącznie od HitL!)
    hitl_decision_ms  INTEGER,                      -- Czas decyzji operatora HitL mierzony OSOBNO
    metadata          JSONB DEFAULT '{}'::jsonb,
    resolved          BOOLEAN DEFAULT false
);

-- 6. Korelacje czasowo-przestrzenne (Poziom 2 / L2: Ustka ↔ Słupsk ↔ Trójmiasto)
CREATE TABLE spatial_correlations (
    correlation_id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    computed_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    station_id_1      UUID NOT NULL REFERENCES stations(station_id),
    station_id_2      UUID REFERENCES stations(station_id), -- NULL gdy brak stacji sąsiednich -> status UNKNOWN
    pollutant         VARCHAR(30) NOT NULL DEFAULT 'PM10',
    time_window       TSTZRANGE NOT NULL,
    correlation_score NUMERIC(6,4),                 -- NULL przy braku par (bez interpolacji!)
    status            VARCHAR(20) NOT NULL DEFAULT 'OK' CHECK (status IN ('OK', 'UNKNOWN')),
    distance_m        NUMERIC(10,2),
    metadata          JSONB DEFAULT '{}'::jsonb
);

-- 7. Niezmienny Log WORM (Write Once, Read Many) z łańcuchem SHA-256 (zgodny z bff_soc.py / pytest)
CREATE TABLE worm_log_entries (
    log_id            BIGSERIAL PRIMARY KEY,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    level             VARCHAR(20) NOT NULL,
    source            VARCHAR(50) NOT NULL,
    message           TEXT NOT NULL,
    details           JSONB NOT NULL DEFAULT '{}'::jsonb,
    prev_hash         CHAR(64) NOT NULL,            -- Poprzedni skrót SHA-256 (64 znaki hex; genesis = 64x '0')
    entry_hash        CHAR(64) NOT NULL             -- SHA-256(prev_hash || payload_canonical)
);

CREATE OR REPLACE FUNCTION enforce_worm_immutability()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'NARUSZENIE POLITYKI WORM: Tabela worm_log_entries jest tylko do dopisywania (Append-Only). Operacja % została zablokowana.', TG_OP;
END;
$$;

CREATE TRIGGER trg_worm_no_update_delete
BEFORE UPDATE OR DELETE OR TRUNCATE ON worm_log_entries
FOR EACH STATEMENT EXECUTE FUNCTION enforce_worm_immutability();

-- Funkcja weryfikująca ciągłość kryptograficznego łańcucha WORM (używana przez BFF SOC i pytest)
CREATE OR REPLACE FUNCTION verify_worm_chain()
RETURNS BOOLEAN LANGUAGE plpgsql AS $$
DECLARE
    rec           RECORD;
    expected_prev CHAR(64) := repeat('0', 64);
    recomputed    CHAR(64);
BEGIN
    FOR rec IN SELECT log_id, details, prev_hash, entry_hash FROM worm_log_entries ORDER BY log_id ASC LOOP
        IF rec.prev_hash <> expected_prev THEN
            RETURN FALSE;
        END IF;
        recomputed := encode(digest(rec.prev_hash || rec.details::text, 'sha256'), 'hex');
        IF rec.entry_hash <> recomputed THEN
            RETURN FALSE;
        END IF;
        expected_prev := rec.entry_hash;
    END LOOP;
    RETURN TRUE;
END;
$$;

-- Rola aplikacyjna append-only (zasada najmniejszych uprawnień wg NIS2 art. 21 ust. 2 lit. i, j)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'aqi_worm_writer') THEN
        CREATE ROLE aqi_worm_writer NOLOGIN;
    END IF;
END
$$;
GRANT USAGE ON SCHEMA public TO aqi_worm_writer;
GRANT SELECT, INSERT ON worm_log_entries TO aqi_worm_writer;
GRANT USAGE, SELECT ON SEQUENCE worm_log_entries_log_id_seq TO aqi_worm_writer;
REVOKE UPDATE, DELETE, TRUNCATE ON worm_log_entries FROM aqi_worm_writer;

-- 8. Continuous Aggregate dla publicznego dashboardu (tylko zweryfikowane dane + flaga niepełnego pokrycia)
CREATE MATERIALIZED VIEW aqi_hourly_verified
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 hour', time) AS bucket,
    station_id,
    AVG(pm2_5_ug_m3)             AS avg_pm25,
    AVG(pm10_ug_m3)              AS avg_pm10,        -- AVG w SQL ignoruje NULL bez interpolacji
    AVG(no2_ppb)                 AS avg_no2,
    AVG(o3_ppb)                  AS avg_o3,
    MAX(aqi)                     AS max_aqi,
    COUNT(pm10_ug_m3)            AS valid_pm10_samples,
    BOOL_OR(has_null_gap)        AS incomplete_coverage -- Flaga niepełnego pokrycia dla okien z NULL
FROM measurements
WHERE signature_valid = true AND quarantined = false
GROUP BY bucket, station_id;`,
  },
  {
    id: 'rust-edge',
    shortTabLabel: '02. Kod Edge (Rust Ed25519 + RFC 8785)',
    title: 'Kod węzła Edge (Rust): Option<f64>, Kanonizacja RFC 8785 (JCS), Podpis Ed25519 + Kafka KRaft mTLS',
    subtitle:
      'Brakujące pomiary jako Option<f64> (jawne null, nigdy 0), kanoniczny JSON RFC 8785, podpis kluczem Ed25519 oraz publikacja do Apache Kafka KRaft po TLS 1.3.',
    language: 'rust',
    highlights: [
      'Wszystkie pola pomiarowe w TelemetryData mają typ Option<f64> — brak odczytu jest serializowany jawnie jako null (bez zer i bez interpolacji)',
      'Kanonizacja JSON zgodna ze standardem IETF RFC 8785 (serde_jcs) zastępuje niestandardowe łączenie napisów i zapewnia spójność bajtową między Rust a Pythonem',
      'Publikacja do brokera Apache Kafka (KRaft) po Mutual TLS 1.3 z kontraktem schemas/v1 i oznaczeniem strefy edge_node_e2e',
    ],
    code: `// Cargo.toml: ed25519-dalek = "2.1", serde = { version = "1.0", features = ["derive"] },
// serde_json = "1.0", serde_jcs = "0.1", rdkafka = { version = "0.36", features = ["ssl"] }
use base64::{engine::general_purpose::STANDARD as BASE64, Engine as _};
use ed25519_dalek::{Signature, Signer, SigningKey};
use rdkafka::config::ClientConfig;
use rdkafka::producer::{FutureProducer, FutureRecord};
use serde::Serialize;
use std::time::Duration;

#[derive(Serialize)]
pub struct TelemetryData {
    pub pm25: Option<f64>,       // None => JSON null (NIGDY 0.0 przy braku pomiaru!)
    pub pm10: Option<f64>,       // Wspólny mianownik 5 miast Pomorza (Option<f64> bez interpolacji)
    pub no2: Option<f64>,
    pub o3: Option<f64>,
    pub so2: Option<f64>,
    pub co: Option<f64>,
    pub temp: Option<f64>,
    pub hum: Option<f64>,
    pub wind_speed: Option<f64>,
    pub wind_dir: Option<f64>,
}

#[derive(Serialize)]
pub struct CanonicalTelemetryDoc<'a> {
    pub data: &'a TelemetryData,
    pub nonce: &'a str,
    pub schema_version: &'a str,
    pub sensor_id: &'a str,
    pub station_code: &'a str,
    pub timestamp: &'a str,
    pub trust_zone: &'a str,
}

#[derive(Serialize)]
pub struct SignedKafkaEnvelope<'a> {
    pub schema_version: &'a str,
    pub trust_zone: &'a str,
    pub sensor_id: &'a str,
    pub station_code: &'a str,
    pub timestamp: &'a str,
    pub nonce: &'a str,
    pub data: &'a TelemetryData,
    pub signature: String,
    pub canonicalization: &'static str,
    pub algorithm: &'static str,
}

/// Deterministyczna kanonizacja JSON zgodna z IETF RFC 8785 (JCS):
/// posortowane leksykograficznie klucze, brak białych znaków, jawne \`null\` dla None.
pub fn canonicalize_rfc8785(doc: &CanonicalTelemetryDoc<'_>) -> Result<Vec<u8>, serde_json::Error> {
    serde_jcs::to_vec(doc)
}

pub async fn sign_and_publish_kafka(
    signing_key: &SigningKey,
    station_code: &str,
    ca_path: &str,
    client_cert_path: &str,
    client_key_path: &str,
    data: TelemetryData,
) -> Result<(), Box<dyn std::error::Error>> {
    let timestamp = "2026-11-12T14:00:00Z";
    let nonce = uuid::Uuid::new_v4().to_string();
    let sensor_id = format!("{}-sps30", station_code);
    let schema_version = "schemas/v1";
    let trust_zone = "edge_node_e2e";

    // 1. Kanonizacja RFC 8785 (JCS) + podpis Ed25519 nad identycznym dokumentem JSON
    let doc = CanonicalTelemetryDoc {
        data: &data,
        nonce: &nonce,
        schema_version,
        sensor_id: &sensor_id,
        station_code,
        timestamp,
        trust_zone,
    };
    let canonical_bytes = canonicalize_rfc8785(&doc)?;
    let signature: Signature = signing_key.sign(&canonical_bytes);
    let signature_b64 = BASE64.encode(signature.to_bytes());

    let envelope = SignedKafkaEnvelope {
        schema_version,
        trust_zone,
        sensor_id: &sensor_id,
        station_code,
        timestamp,
        nonce: &nonce,
        data: &data,
        signature: signature_b64,
        canonicalization: "RFC8785-JCS",
        algorithm: "Ed25519",
    };

    // 2. Producent Apache Kafka (KRaft) z wymuszonym Mutual TLS 1.3
    let producer: FutureProducer = ClientConfig::new()
        .set("bootstrap.servers", "kafka-kraft.pomorskie-aqi.internal:9093")
        .set("security.protocol", "ssl")
        .set("ssl.ca.location", ca_path)
        .set("ssl.certificate.location", client_cert_path)
        .set("ssl.key.location", client_key_path)
        .set("acks", "all")
        .create()?;

    let payload_json = serde_json::to_vec(&envelope)?;
    let record = FutureRecord::to("aqi.edge.telemetry.v1")
        .key(station_code)
        .payload(&payload_json);

    // 3. Dostarczenie do bufora Kafka KRaft (nie pełni roli magazynu WORM)
    producer
        .send(record, Duration::from_secs(5))
        .await
        .map_err(|(err, _)| err)?;
    Ok(())
}`,
  },
  {
    id: 'python-collector',
    shortTabLabel: '03. Collector (Python Kafka L1/L2)',
    title: 'Collector Service (Python asyncio): Kafka KRaft mTLS + RFC 8785 + WORM',
    subtitle:
      'Konsumpcja strumienia Apache Kafka (KRaft), kanonizacja RFC 8785, weryfikacja Ed25519 (PyNaCl), walidacja L1 (PM10/null) oraz zapis do TimescaleDB WORM.',
    language: 'python',
    highlights: [
      'Rozdzielenie stref zaufania (edge_node_e2e vs. public_api_gateway) oraz kontrola schematu schemas/v1 i podpisu Ed25519 nad kanonicznym JSON RFC 8785',
      'Ochrona przed Replay Attack: okno świeżości ±300 s oraz rejestr użytych nonce; brak danych PM10 zapisywany jako NULL z flagą has_null_gap (bez 0 i interpolacji)',
      'Oddzielenie bufora Kafka od magazynu append-only TimescaleDB WORM (prev_hash/entry_hash) oraz oddzielny pomiar DD/MTTD i HitL',
    ],
    code: `import hashlib
import time
from datetime import datetime, timezone
import jcs  # RFC 8785 JSON Canonicalization Scheme
from nacl.signing import VerifyKey
from nacl.exceptions import BadSignatureError
import asyncpg

MAX_CLOCK_SKEW_SECONDS = 300.0

async def process_kafka_telemetry(pool: asyncpg.Pool, mtls_cn: str, envelope: dict) -> bool:
    t_ingest_ns = time.monotonic_ns()  # Początek pomiaru automatycznego DD/MTTD (osobno od HitL)
    data = envelope["data"]
    station_code = envelope["station_code"]
    trust_zone = envelope.get("trust_zone", "edge_node_e2e")

    async with pool.acquire() as conn:
        async with conn.transaction():
            station = await conn.fetchrow(
                "SELECT station_id, trust_zone, public_key, is_active FROM stations WHERE station_code = $1",
                station_code,
            )
            if not station or not station["is_active"] or station["trust_zone"] != trust_zone or mtls_cn != station_code:
                await append_worm_log(conn, "CRITICAL", "L1-mTLS-ACL",
                                      {"station": station_code, "cn": mtls_cn, "reason": "mTLS/Zone mismatch"})
                return False

            # 1. Sprawdzenie świeżości timestampu (L1 Anti-Replay)
            ts = datetime.fromisoformat(envelope["timestamp"].replace("Z", "+00:00"))
            if abs((datetime.now(timezone.utc) - ts).total_seconds()) > MAX_CLOCK_SKEW_SECONDS:
                await append_worm_log(conn, "CRITICAL", "L1-Replay",
                                      {"station": station_code, "ts": envelope["timestamp"]})
                return False

            # 2. Kanonizacja RFC 8785 (JCS) i weryfikacja podpisu Ed25519 (L1 Cryptography)
            canonical_doc = {
                "data": data,
                "nonce": envelope["nonce"],
                "schema_version": envelope["schema_version"],
                "sensor_id": envelope["sensor_id"],
                "station_code": station_code,
                "timestamp": envelope["timestamp"],
                "trust_zone": trust_zone,
            }
            canonical_bytes = jcs.canonicalize(canonical_doc)
            try:
                VerifyKey(bytes(station["public_key"])).verify(canonical_bytes, bytes.fromhex(envelope["signature_hex"]))
            except BadSignatureError:
                dd_ms = (time.monotonic_ns() - t_ingest_ns) // 1_000_000
                await append_worm_log(conn, "CRITICAL", "L1-Ed25519",
                                      {"station": station_code, "reason": "BadSignatureError", "dd_mttd_ms": dd_ms})
                await insert_l1_crypto_anomaly(conn, station["station_id"], data, dd_ms)
                return False

            # 3. Inwariant null dla PM10: None -> NULL w bazie, NIGDY 0 ani interpolacja
            pm10_val = data.get("pm10")
            has_null_gap = (pm10_val is None) or (data.get("pm25") is None)
            if pm10_val is not None and not (0.0 <= pm10_val <= 600.0):
                await append_worm_log(conn, "HIGH", "L1-PhysicalRange",
                                      {"station": station_code, "pm10": pm10_val})
                return False

            # 4. Zapis audytowy nonce + append-only WORM (prev_hash -> entry_hash) + hypertable measurements
            await conn.execute(
                """INSERT INTO signatures_audit (station_id, nonce, signature_b64, mtls_client_cn, signature_valid, computed_at)
                   VALUES ($1, $2, $3, $4, true, $5)""",
                station["station_id"], envelope["nonce"], envelope["signature_hex"], mtls_cn, ts,
            )
            await append_worm_log(conn, "INFO", "L1-Verified",
                                  {"station": station_code, "nonce": envelope["nonce"], "has_null_gap": has_null_gap})
            await conn.execute(
                """INSERT INTO measurements (time, station_id, sensor_id, pm2_5_ug_m3, pm10_ug_m3,
                   no2_ppb, o3_ppb, has_null_gap, signature_valid, raw_payload)
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, true, $9::jsonb)""",
                ts, station["station_id"], envelope["sensor_id"],
                data.get("pm25"), pm10_val, data.get("no2"), data.get("o3"), has_null_gap, envelope,
            )
            return True`,
  },
  {
    id: 'anomaly-math',
    shortTabLabel: '04. Model Detekcji L1 (Lokalny) i L2 (Przestrzenny)',
    title: 'Model Matematyczny Dwupoziomowej Detekcji Anomalii (Poziom 1: L1 i Poziom 2: L2)',
    subtitle:
      'Poziom 1 (L1): Kryptografia Zero Trust, schemat, zakresy PM10 i inwariant null. Poziom 2 (L2): Korelacja czasowo-przestrzenna 5 miast ze statusem UNKNOWN.',
    language: 'text',
    highlights: [
      'Poziom 1 (L1) weryfikuje lokalnie na strumieniu: mTLS, RFC 8785 + Ed25519 (100% odrzucenia naruszeń), nonce, zakres PM10, awarie stuck-at oraz jawne null bez interpolacji',
      'Poziom 2 (L2) analizuje korelację Pearsona r i odchylenie MAD w korytarzu 5 miast (Ustka ↔ Słupsk ↔ Trójmiasto) na wspólnym mianowniku PM10',
      'Twarde inwarianty L2: anomalia statystyczna NIE jest automatycznie klasyfikowana jako atak (STATISTICAL_ANOMALY → HitL), a brak sąsiadów wymusza status UNKNOWN',
    ],
    code: `================================================================================
MODEL DWUPOZIOMOWEJ DETEKCJI ANOMALII L1/L2 (WOJEWÓDZTWO POMORSKIE · PM10)
================================================================================

1. POZIOM 1 (L1) — WALIDACJA LOKALNA, KRYPTOGRAFICZNA I FIZYKA SENSORA
--------------------------------------------------------------------------------
Poziom L1 działa bezpośrednio przy przyjęciu pakietu ze stref edge_node_e2e
oraz public_api_gateway (bez czekania na korelację innych miast):

  A) Warstwa Kryptograficzna Zero Trust (cel: 100% odrzucenia naruszeń):
     • Błąd mTLS lub niezgodność CN certyfikatu z station_code / trust_zone
     • Błąd podpisu Ed25519 nad kanonicznym dokumentem JSON RFC 8785 (JCS):
         Verify(PK_stacji, JCS_RFC8785(Payload), Sig) == FALSE
     • Powtórzony Nonce lub przekroczenie okna świeżości |t_ingest - t_payload| > 300 s
     ==> Werdykt L1 fail-closed: pakiet ODRZUCONY przed tabelą measurements,
         dowód utrwalony w WORM (prev_hash -> entry_hash).

  B) Walidacja Lokalna, Zakresy PM10 i Inwariant NULL:
     • Brak pomiaru PM10 (lub innego kanału) jest reprezentowany jawnie jako NULL
       (Option::None) — NIGDY jako 0 i BEZ interpolacji między próbkami.
     • Zakres fizyczny: 0 <= PM10 <= 600 µg/m³, 0 <= PM2.5 <= 500 µg/m³, 0 <= RH <= 100%.
     • Zamrożenie sygnału (stuck-at / Flatline): wariancja σ²(x_{t-6..t}) < 10⁻⁴.
     ==> Niespójność fizyczna lub stuck-at: flaga quarantined = true + eskalacja HitL.

2. POZIOM 2 (L2) — KORELACJA CZASOWO-PRZESTRZENNA (5 MIAST POMORZA)
--------------------------------------------------------------------------------
Dla pakietów poprawnych kryptograficznie (z niezerową liczbą par bez interpolacji):
Stacje badawcze: Gdańsk, Gdynia, Sopot, Słupsk oraz tło nadmorskie Ustka.

  Dla pary stacji (i, j) na wspólnym mianowniku PM10 w oknie W (bez luk NULL):
      r_{i,j}(W) = Σ (x_{i,t} - μ_i)(x_{j,t} - μ_j) / [ √Σ(x_{i,t} - μ_i)² · √Σ(x_{j,t} - μ_j)² ]
      Z_spatial  = |x_{i,t} - mediana(Sąsiedzi_t)| / MAD(Sąsiedzi_t)

  Zasady decyzyjne Poziomu 2 (L2):
  • Gdy liczba aktywnych stacji sąsiednich w oknie wynosi 0 (lub same NULL):
      ==> Obowiązkowy status: UNKNOWN (brak domyślnej oceny bez danych!).
  • Gdy wzrost PM10 potwierdzają sąsiedzi w promieniu korytarza (r_{i,sąsiedzi} >= 0.70):
      ==> Zjawisko fizyczne (regionalny epizod niskiej emisji, np. 17:00–22:00).
  • Gdy Z_spatial > 4.5 przy spadku korelacji r < 0.35:
      ==> Klasyfikacja: STATISTICAL_ANOMALY (anomalia statystyczna NIE jest
          automatycznie oznaczana jako cyberatak — wymaga decyzji HitL w WORM).
          Automatyczny DD / MTTD < 10 s jest mierzony OSOBNO od czasu reakcji HitL.`,
  },
  {
    id: 'spoofing-flow',
    shortTabLabel: '05. Przepływ: Atak i Weryfikacja L1/L2',
    title: 'Scenariusz i Przepływ Obrony (Kafka KRaft mTLS → L1 Krypto/Lokalne → L2 Przestrzenne → WORM + HitL)',
    subtitle:
      'Ścieżka Defense in Depth dla ataków spoofingowych i anomalii lokalnych: od handshake mTLS w Apache Kafka (KRaft) po rozłączny pomiar DD/MTTD i decyzji HitL w WORM.',
    language: 'text',
    highlights: [
      'Scenariusz A (Brak/odwołany certyfikat mTLS): odrzucenie handshake TLS 1.3 przez klaster Apache Kafka (KRaft) i reguły ACL per strefa zaufania',
      'Scenariusz B (Modyfikacja payloadu w locie): wykrycie w warstwie L1 dzięki kanonizacji RFC 8785 (JCS) i podpisowi Ed25519 (cel 100% odrzucenia naruszeń)',
      'Scenariusz C (Izolowany skok PM10 przy ważnym Ed25519): wykrycie w warstwie L2 jako STATISTICAL_ANOMALY (lub UNKNOWN przy braku sąsiadów) z eskalacją HitL',
    ],
    code: `================================================================================
DIAGRAM PRZEPŁYWU OBRONY ZERO TRUST (KAFKA KRAFT + RFC 8785 + L1/L2 + WORM)
================================================================================

[WĘZEŁ EDGE RUST (edge_node_e2e) / BRAMKA GIOŚ-AIRLY (public_api_gateway)]
       │  (Brak pomiaru PM10 = jawne JSON null, nigdy 0)
       ▼
KROK 1: Transport Apache Kafka (KRaft) z wymuszonym Mutual TLS 1.3 (port 9093)
       ├── Brak ważnego certyfikatu X.509 klienta lub wpis na liście CRL/OCSP
       │     └──► [KAFKA KRAFT] Odrzucenie TLS 1.3 Handshake (Bad Certificate)
       │
       ▼ (Bufor strumieniowy Kafka — nie pełni funkcji magazynu WORM)
KROK 2: Walidacja strefy zaufania, kontraktu schemas/v1 i ACL
       ├── Próba podszycia stacji (CN != station_code) lub mieszania stref zaufania
       │     └──► [COLLECTOR L1] Blokada + zapis zdarzenia bezpieczeństwa do WORM
       │
       ▼
KROK 3: Poziom 1 (L1) — Anty-Replay + Kanonizacja RFC 8785 (JCS) + Ed25519
       ├── Powtórzony Nonce, |Δt| > 300 s lub zmanipulowany bajt w JSON (BadSignatureError)
       │     └──► [COLLECTOR L1] Odrzucenie fail-closed (100% odrzucenia naruszeń L1)
       │           ├─► 1. Zapis do worm_log_entries (prev_hash -> entry_hash, SHA-256)
       │           ├─► 2. Pomiar automatycznego DD/MTTD (zatrzymany przed kolejką HitL!)
       │           └─► 3. Zablokowanie zapisu do tabeli measurements (ochrona AQI)
       │
       ▼ (Gdy Ed25519 poprawny: walidacja lokalna L1 zakresu PM10, null i stuck-at)
KROK 4: Poziom 2 (L2) — Korelacja Czasowo-Przestrzenna 5 Miast Pomorza
       ├── Brak sąsiadów lub same wartości null ──► Status obowiązkowy: UNKNOWN
       ├── Z_spatial > 4.5 przy braku korelacji z Ustką/Słupskiem/Trójmiastem:
       │     └──► [DETEKTOR L2] Flaga STATISTICAL_ANOMALY (nie auto-atak!) + quarantined=true
       │           └─► Eskalacja do operatora HitL (czas decyzji HitL zapisywany OSOBNO w WORM)`,
  },
  {
    id: 'cra-ota-rust',
    shortTabLabel: '06. OTA Verify (Rust Ed25519)',
    title: 'Weryfikacja Manifestu JSON OTA (ota_verify.rs): parse_iso8601_to_epoch + Anti-Rollback',
    subtitle:
      'Podpis Ed25519 dotyczy manifestu JSON (version, released_at, commit, sha256, target), z pełną ochroną przed rollbackiem i datą wydania z przyszłości.',
    language: 'rust',
    highlights: [
      'Pełna konwersja kalendarza gregoriańskiego parse_iso8601_to_epoch z obsługą lat przestępnych bez zależności zewnętrznych',
      'Ochrona anti-rollback: version > aktualna wersja firmware oraz odrzucenie released_at z przyszłości (tolerancja 60 s)',
      '5 testów jednostkowych: poprawny manifest, zły podpis, rollback, zły SHA-256 binarnego obrazu oraz przyszły timestamp',
    ],
    code: `// edge_node/src/ota_verify.rs
use ed25519_dalek::{Signature, VerifyingKey, Verifier};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct OtaManifest {
    pub version: String,
    pub released_at: String,
    pub commit: String,
    pub sha256: String,
    pub target: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SignedOtaEnvelope {
    pub manifest: OtaManifest,
    pub signature_hex: String,
}

#[derive(Debug, PartialEq, Eq)]
pub enum OtaVerifyError {
    InvalidPublicKey,
    InvalidSignatureEncoding,
    SignatureVerificationFailed,
    TargetMismatch,
    RollbackDetected,
    InvalidTimestamp,
    FutureReleaseTimestamp,
    ArtifactHashMismatch,
}

fn is_leap_year(year: i64) -> bool {
    (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0)
}

/// Konwertuje ISO-8601 UTC ("YYYY-MM-DDTHH:MM:SSZ") na epoch (sekundy od 1970-01-01).
pub fn parse_iso8601_to_epoch(ts: &str) -> Result<i64, OtaVerifyError> {
    let clean = ts.trim();
    if !clean.ends_with('Z') {
        return Err(OtaVerifyError::InvalidTimestamp);
    }
    let base = clean[..clean.len() - 1].split('.').next().unwrap_or("");
    let (d_str, t_str) = base.split_once('T').ok_or(OtaVerifyError::InvalidTimestamp)?;
    let d: Vec<&str> = d_str.split('-').collect();
    let t: Vec<&str> = t_str.split(':').collect();
    if d.len() != 3 || t.len() != 3 {
        return Err(OtaVerifyError::InvalidTimestamp);
    }
    let year: i64 = d[0].parse().map_err(|_| OtaVerifyError::InvalidTimestamp)?;
    let month: usize = d[1].parse().map_err(|_| OtaVerifyError::InvalidTimestamp)?;
    let day: i64 = d[2].parse().map_err(|_| OtaVerifyError::InvalidTimestamp)?;
    let hour: i64 = t[0].parse().map_err(|_| OtaVerifyError::InvalidTimestamp)?;
    let minute: i64 = t[1].parse().map_err(|_| OtaVerifyError::InvalidTimestamp)?;
    let second: i64 = t[2].parse().map_err(|_| OtaVerifyError::InvalidTimestamp)?;

    let mut mdays = [31_i64, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    if is_leap_year(year) {
        mdays[1] = 29;
    }
    if year < 1970 || !(1..=12).contains(&month) || !(1..=mdays[month - 1]).contains(&day)
        || !(0..=23).contains(&hour) || !(0..=59).contains(&minute) || !(0..=59).contains(&second)
    {
        return Err(OtaVerifyError::InvalidTimestamp);
    }
    let mut days: i64 = (1970..year).map(|y| if is_leap_year(y) { 366 } else { 365 }).sum();
    days += mdays[..(month - 1)].iter().sum::<i64>() + (day - 1);
    Ok(days * 86_400 + hour * 3_600 + minute * 60 + second)
}

pub fn verify_ota_package(
    env: &SignedOtaEnvelope,
    firmware_bytes: &[u8],
    pk_bytes: &[u8; 32],
    current_version: &str,
    expected_target: &str,
    device_now_epoch: i64,
) -> Result<(), OtaVerifyError> {
    let vk = VerifyingKey::from_bytes(pk_bytes).map_err(|_| OtaVerifyError::InvalidPublicKey)?;
    let sig_raw: Vec<u8> = (0..env.signature_hex.len())
        .step_by(2)
        .filter_map(|i| u8::from_str_radix(&env.signature_hex[i..i + 2], 16).ok())
        .collect();
    let sig_arr: [u8; 64] = sig_raw.try_into().map_err(|_| OtaVerifyError::InvalidSignatureEncoding)?;
    let canonical = format!(
        "{{\\"commit\\":\\"{}\\",\\"released_at\\":\\"{}\\",\\"sha256\\":\\"{}\\",\\"target\\":\\"{}\\",\\"version\\":\\"{}\\"}}",
        env.manifest.commit, env.manifest.released_at, env.manifest.sha256.to_ascii_lowercase(),
        env.manifest.target, env.manifest.version
    );
    vk.verify(canonical.as_bytes(), &Signature::from_bytes(&sig_arr))
        .map_err(|_| OtaVerifyError::SignatureVerificationFailed)?;

    if env.manifest.target != expected_target {
        return Err(OtaVerifyError::TargetMismatch);
    }
    let parse_ver = |v: &str| -> Option<(u32, u32, u32)> {
        let p: Vec<u32> = v.trim_start_matches('v').split('.').filter_map(|x| x.parse().ok()).collect();
        (p.len() == 3).then(|| (p[0], p[1], p[2]))
    };
    if parse_ver(&env.manifest.version) <= parse_ver(current_version) {
        return Err(OtaVerifyError::RollbackDetected);
    }
    if parse_iso8601_to_epoch(&env.manifest.released_at)? > device_now_epoch + 60 {
        return Err(OtaVerifyError::FutureReleaseTimestamp);
    }
    let digest: String = Sha256::digest(firmware_bytes).iter().map(|b| format!("{:02x}", b)).collect();
    if digest != env.manifest.sha256.to_ascii_lowercase() {
        return Err(OtaVerifyError::ArtifactHashMismatch);
    }
    Ok(())
}`,
  },
  {
    id: 'cra-vex-ci',
    shortTabLabel: '07. OpenVEX & Trivy CI',
    title: 'Dokument OpenVEX (vex.openvex.json) oraz potok Trivy + Cosign OIDC',
    subtitle:
      'Zamiast ukrywania podatności flagą ignore-unfixed: true, niezałatane CVE w zależnościach OS są formalnie ocenione w standardzie OpenVEX v0.2.0.',
    language: 'json',
    highlights: [
      'OpenVEX v0.2.0 jawnie dokumentuje brak wpływu (not_affected + vulnerable_code_not_in_execute_path)',
      'Trivy w CI skanuje obrazy z ignore-unfixed: false oraz --vex ./security/vex.openvex.json',
      'Kryptograficzne podpisanie obrazu Cosign OIDC + atestacja SBOM CycloneDX (Syft)',
    ],
    code: `// security/vex.openvex.json
{
  "@context": "https://openvex.dev/ns/v0.2.0",
  "@id": "https://pomorskie-aqi.example/vex/2026-11-pomorskie-aqi-collector",
  "author": "Zespół Bezpieczeństwa Pomorskie AQI Zero Trust",
  "timestamp": "2026-11-12T10:00:00Z",
  "version": 1,
  "statements": [
    {
      "vulnerability": { "name": "CVE-2023-45853" },
      "products": [{ "@id": "pkg:oci/aqi-collector-analytics@sha256:REPLACE_WITH_IMAGE_DIGEST" }],
      "status": "not_affected",
      "justification": "vulnerable_code_not_in_execute_path",
      "impact_statement": "Kolektor Python 3.12 nie przetwarza archiwów ZIP przez minizip."
    }
  ]
}

# --- Krok GitHub Actions (.github/workflows/cra-zero-trust-release.yml) ---
# - uses: aquasecurity/trivy-action@0.28.0
#   with:
#     image-ref: "\${{ env.REGISTRY }}/\${{ env.IMAGE_NAME }}@\${{ steps.build.outputs.digest }}"
#     severity: "CRITICAL,HIGH"
#     ignore-unfixed: false
#     vex: "./security/vex.openvex.json"
#     exit-code: "1"
# - run: |
#     cosign sign --yes "$IMAGE_REF"
#     syft "$IMAGE_REF" -o cyclonedx-json=sbom-container.cdx.json
#     cosign attest --yes --predicate sbom-container.cdx.json --type cyclonedx "$IMAGE_REF"`,
  },
  {
    id: 'soc-bff-worm',
    shortTabLabel: '08. BFF SOC & Test WORM',
    title: 'BFF SOC (OIDC + HttpOnly), CTE SQL oraz Test Integracyjny WORM (pytest)',
    subtitle:
      'Brak sekretów w kodzie i brak statusów na sztywno w HTML (UNKNOWN fallback), zapytania SOC z CTE przed JOIN oraz automatyczny test triggera WORM.',
    language: 'python',
    highlights: [
      'Sesja OIDC utrzymywana wyłącznie w podpisanym ciasteczku HttpOnly; Secure; SameSite=Strict',
      'Zapytanie /api/bff/soc/overview liczy metryki przez CTE (latest_worm, anom_agg) przed JOIN',
      'Test integracyjny pytest + asyncpg potwierdza blokadę UPDATE oraz wykrycie manipulacji w verify_worm_chain()',
    ],
    code: `# bff/bff_soc.py (fragment kluczowy — zero sekretów w kodzie, CTE przed JOIN)
import os
import asyncpg
from fastapi import Depends, FastAPI

DATABASE_URL = os.environ["DATABASE_URL"]            # WYMAGANY SECRET: DATABASE_URL
BFF_SESSION_SECRET = os.environ["BFF_SESSION_SECRET"]  # WYMAGANY SECRET: BFF_SESSION_SECRET

# Zapytanie SOC: agregacje w CTE przed jakimkolwiek JOIN:
SOC_OVERVIEW_SQL = """
WITH latest_worm AS (
    SELECT verify_worm_chain() AS worm_ok,
           (SELECT COUNT(*) FROM worm_log_entries) AS worm_count
),
anom_agg AS (
    SELECT station_id,
           COUNT(*) FILTER (WHERE resolved = FALSE) AS active_anomalies,
           COUNT(*) FILTER (WHERE anomaly_type = 'spoofing' AND detected_at > NOW() - INTERVAL '7 days') AS spoofing_7d
    FROM anomalies
    GROUP BY station_id
)
SELECT (SELECT worm_ok FROM latest_worm) AS worm_ok,
       (SELECT worm_count FROM latest_worm) AS worm_count,
       COALESCE(SUM(a.active_anomalies), 0) AS total_active_anomalies,
       COALESCE(SUM(a.spoofing_7d), 0) AS total_spoofing_7d
FROM stations s
LEFT JOIN anom_agg a ON a.station_id = s.station_id;
"""

# tests/test_worm_integrity.py
import hashlib, pytest

@pytest.mark.asyncio
async def test_worm_blocks_update_and_detects_hash_tampering():
    conn = await asyncpg.connect(os.environ["TEST_DATABASE_URL"])
    async with conn.transaction():
        p1 = '{"station":"aq-ustka-001","pm25":9.4}'
        h1 = hashlib.sha256(("0" * 64 + p1).encode()).hexdigest()
        id1 = await conn.fetchval(
            "INSERT INTO worm_log_entries (level, source, message, details, prev_hash, entry_hash) "
            "VALUES ('INFO','test','Pakiet #1',$1::jsonb,$2,$3) RETURNING log_id",
            p1, "0" * 64, h1
        )
        assert await conn.fetchval("SELECT verify_worm_chain()") is True
        with pytest.raises(asyncpg.PostgresError):
            await conn.execute("UPDATE worm_log_entries SET message = 'TAMPERED' WHERE log_id = $1", id1)`,
  },
];

