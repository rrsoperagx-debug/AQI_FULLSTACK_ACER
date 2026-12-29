# Live telemetry evaluation

- Generated: 2026-12-29T10:58:17.017111+00:00
- Host: rrs-aspireal1654p (Linux-7.0.4-76070004-generic-x86_64-with-glibc2.43)
- Git commit: da91708671d44cc198307b3bd00b02812fc58714
- Corpus SHA-256: 116bb0f3b8909279d1c720af96133b96cbab18f744648921140eff89f44d40fa
- Simulation: yes

## Detection delay

- N = 100, p50 = 1.92 ms, p95 = 2.48 ms, p99 = 2.81 ms, max = 2.82 ms
- Criterion max < 10000 ms: met

## Classifications

- MISSING_MEASUREMENT: 20
- STATISTICAL_CHECK_REQUIRED: 20
- UNKNOWN: 20
- VALID: 40

## WORM

- Written: 100, verified: 100, tamper detected: True

## DLQ gate

- Rejected: 6/6, false bypasses: 0
- INVALID_JSON: INVALID_JSON
- SCHEMA_VIOLATION: VALIDATION_ERROR
- INVALID_INTEGRITY: INVALID_INTEGRITY
- INVALID_SIGNATURE: INVALID_SIGNATURE
- UNKNOWN_EVENT_TYPE: VALIDATION_ERROR
- SIMULATION_MISMATCH: VALIDATION_ERROR

## Limitations

- Simulation corpus, not GIOŚ ground truth.
- Deterministic path only: no Kafka, LLM or HitL time.
- Ephemeral evaluation key, not the production key registry.
- Local append-only JSONL WORM prototype, not legal retention.
