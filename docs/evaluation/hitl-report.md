# HitL evaluation

- Generated: 2026-12-29T11:16:38.602233+00:00
- Host: rrs-aspireal1654p (Linux-7.0.4-76070004-generic-x86_64-with-glibc2.43)
- Git commit: c078fd9b25d4e8d2ed39cc1c7756593c253cc398
- Corpus SHA-256: 116bb0f3b8909279d1c720af96133b96cbab18f744648921140eff89f44d40fa
- Simulation: yes

- Corpus N = 100, HitL eligible = 60, share = 0.6
- Simulated operator delay: 0.05 s
- Pause to decision: n = 60, p50 = 67.04 ms, p95 = 69.65 ms, max = 71.77 ms
- Resume overhead: n = 60, p50 = 5.73 ms, p95 = 7.06 ms, max = 8.0 ms

## Limitations

- Operator delay is a fixed simulated schedule, not human performance.
- Simulation corpus, not GIOŚ ground truth.
- HitL share depends on the corpus scenario mix.
- Detection delay is measured separately in live telemetry.
