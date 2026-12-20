<div align="center">

# Pomorskie AQI Zero Trust

### Environmental telemetry, anomaly insight, and security-aware system design.

An interactive Angular workspace for exploring air-quality telemetry across Poland’s Pomeranian region. Bring together an AQI dashboard, Zero Trust simulations, anomaly analysis, WORM audit concepts, and architecture references in one experience.

[Live Demo](https://pomorskie-aqi-zero-trust.ai.studio/) · [Explore the repository](https://github.com/rrsaiwelt-a11y/Aqi) · [Report an issue](https://github.com/rrsaiwelt-a11y/Aqi/issues) · [Polski](README.pl.md)

[![Angular](https://img.shields.io/badge/Angular-21-DD0031?logo=angular&logoColor=white)](https://angular.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/tests-Vitest-6E9F18?logo=vitest&logoColor=white)](https://vitest.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## Product overview

**Pomorskie AQI Zero Trust** is an interactive application concept for exploring how environmental telemetry can be observed and evaluated through a security-first lens. It combines operational-style views with an explorable reference architecture for locations including Ustka, Słupsk, and the Tricity area.

| Workspace | What it offers |
| --- | --- |
| **AQI Dashboard** | Geographic (Google Maps + heatmap) and time-series (Recharts, D3.js) views of air-quality telemetry. |
| **3D Corridor** | Three.js spatial visualization of the Ustka – Słupsk – Tricity air-quality corridor. |
| **AI SOC Assistant** | Multi-turn Gemini chat with Markdown formatting, Search/Maps grounding, audio transcription, and Firestore SOC cases. |
| **Zero Trust Simulator** | Interactive telemetry packet, S1–S7 DSR scenarios, 6-agent pipeline, and HitL verification simulations. |
| **Anomaly Detection** | A workspace for inspecting unusual telemetry patterns and risk-category breakdowns. |
| **WORM Audit** | An interface for filtering, CSV-exporting, and exploring tamper-evident audit-log concepts. |
| **Architecture & DDL** | Reference material for system architecture, TimescaleDB DDL, Ed25519 signing, and thesis DSR methodology. |

> **Scope:** This repository contains a frontend application and concept demonstrator (`v1.0-concept-demo`). Terms such as mTLS, Ed25519, and WORM describe the system model presented by the project; the UI alone is not proof of a production security deployment or a live AQI data feed.

### Target research stack (thesis concept)

Beyond this Angular UI demonstrator, the target Design Science Research (DSR) system architecture combines **Rust** edge telemetry adapters/signing with deterministic **Python L1/L2** validation and spatial-statistical correlation pipelines orchestrated over **Apache Kafka (KRaft) over mTLS** (with the UI's `mqtt-mtls-status-bar` component illustrating an optional edge-gateway variant not present in the core thesis pipeline), backed by **TimescaleDB/PostGIS WORM** storage. Integrity and regulatory alignment rely on **RFC 8785** JSON canonicalization with Ed25519 signatures, an append-only **SHA-256 chain** audit log, strict **PM10 + `null` invariant** handling (missing readings preserved explicitly as `null`, never `0`, without denominator interpolation), and risk-management controls mapped to **NIS2 Art. 21**.

## Demo & screenshots

Explore the deployed frontend demonstrator at [https://pomorskie-aqi-zero-trust.ai.studio/](https://pomorskie-aqi-zero-trust.ai.studio/), or run the application locally using the instructions below.

<div align="center">

| Preview 1 | Preview 2 | Preview 3 |
| --- | --- | --- |
| ![Pomorskie AQI Zero Trust preview 1](public/assets/aistudio/image_717dc2d6.png) | ![Pomorskie AQI Zero Trust preview 2](public/assets/aistudio/image_9dc195d3.png) | ![Pomorskie AQI Zero Trust preview 3](public/assets/aistudio/image_cb270541.png) |

</div>

## Technology

- **Angular 21** with standalone components and signals
- **TypeScript 5.9** and **RxJS 7**
- **Angular Material/CDK** and **Tailwind CSS 4**
- **Google Maps** integration for geographic context
- **Express 5** and Angular SSR
- **Vitest** and **jsdom** for tests
- **ESLint** / Angular ESLint for linting

## Getting started

### Prerequisites

- Node.js compatible with the Angular 21 toolchain (Node.js 20.19+ recommended)
- npm or Bun
- API credentials for integrations you plan to use (see [Environment configuration](#environment-configuration))

### Install and run

```bash
git clone https://github.com/rrsaiwelt-a11y/Aqi.git
cd Aqi
npm install
npm start
```

The Angular development server is available at `http://localhost:4200` by default.

### Local connection to `magister-aqi-agent`

The dashboard includes a simulation-only detection preview backed by the Python
FastAPI service. Start the backend from the `magister-aqi-agent` project:

```bash
uv sync
uv run uvicorn api:app --host 127.0.0.1 --port 8001
```

Run the frontend with its development configuration (`bun run dev` or
`npm run dev`). Angular's development environment points to
`http://127.0.0.1:8001`; no API credential is exposed to the browser. The
backend allows localhost origins on ports 3000 and 4200 by default. Configure
`AQI_CORS_ORIGINS` on the backend for other origins.

The dashboard action **“Sprawdź w backendzie (symulacja)”** sends the selected
station's PM10 and regional neighbor count to `POST /api/v1/detections/preview`.
This endpoint validates `schemas/v1`, returns a deterministic pre-check, and
does not publish to Kafka, persist to WORM, or decide whether an anomaly is an
attack. Missing PM10 remains `null`; fewer than two neighbors produces
`UNKNOWN`. Production uses same-origin `/api/v1` and expects a reverse proxy to
route it to FastAPI.

For the network-accessible development command (port `3000`):

```bash
npm run dev
```

With Bun:

```bash
bun install
bun run dev
```

## Environment configuration

The repository includes `.env.example` with the expected variables. Create a local environment file and provide values appropriate to your deployment:

```bash
cp .env.example .env
```

```dotenv
GEMINI_API_KEY="your-gemini-api-key"
APP_URL="http://localhost:4200"
GOOGLE_MAPS_API_KEY="your-google-maps-api-key"
```

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY` | Used for Gemini API calls. Keep it secret and never commit a real key. |
| `APP_URL` | Base URL used by the hosted application for self-referential links and endpoints. |
| `GOOGLE_MAPS_API_KEY` | Enables Google Maps functionality. Restrict the key to required APIs and origins. |

Some deployment platforms may inject values through their secrets/runtime configuration. Follow your deployment platform's guidance and never place secrets in source control or public client bundles.

## Developer commands

| Command | Description |
| --- | --- |
| `npm start` | Start the Angular development server. |
| `npm run dev` | Start the app on port `3000`, bound to `0.0.0.0`. |
| `npm run build` | Create a production build. |
| `npm run watch` | Build in development watch mode. |
| `npm test` | Run the configured test suite. |
| `bun run test:core` | Run core TypeScript tests written with `node:test` through Bun's compatible test runner. |
| `npm run lint` | Run Angular linting. |
| `npm run serve:ssr:app` | Serve the generated SSR server bundle after a compatible build. |

## Architecture & code map

```text
src/
├── app/
│   ├── components/
│   │   ├── d3-historical-trend-chart.ts      # D3.js historical AQI/PM trend chart
│   │   ├── d3-threshold-telemetry-chart.ts   # D3.js threshold comparison chart
│   │   ├── google-map-heatmap-overlay.ts     # Regional concentration heatmap overlay
│   │   ├── mqtt-mtls-status-bar.ts           # Optional edge-transport status simulation bar
│   │   └── recharts-last-hour-aqi-panel.ts   # Recharts last-hour Pomorskie AQI panel
│   ├── core/
│   │   ├── ai-persistence-helpers.ts         # Firestore payload sanitization & telemetry context
│   │   ├── ai-persistence-helpers.test.ts    # Helper unit tests
│   │   ├── architecture-blueprints.ts        # Architecture & DDL reference content
│   │   ├── firebase-client.ts                # Firebase app/auth/firestore initialization
│   │   ├── firebase-soc-store.ts             # Firestore SOC sessions & cases store
│   │   ├── google-maps-loader.ts             # Google Maps JS API loader
│   │   ├── markdown-formatter.ts             # AST Markdown parser for AI chat
│   │   ├── markdown-formatter.test.ts        # Markdown parser unit tests
│   │   ├── telemetry-store.ts                # Shared application state and interactions
│   │   ├── thesis-concept.ts                 # Thesis outline, DSR scenarios S1–S7, IEEE refs
│   │   ├── zero-trust-engine.ts              # Zero Trust L1/L2 engine, WORM & DSR metrics
│   │   └── zero-trust-engine.test.ts         # Engine unit tests
│   ├── views/
│   │   ├── ai-assistant-view.ts              # Multi-turn Gemini SOC assistant
│   │   ├── ai-markdown-message.ts            # Structured Markdown message renderer
│   │   ├── anomalies-view.ts                 # Anomaly analytics & risk breakdown
│   │   ├── architecture-view.ts              # Architecture, DDL & thesis concept workspace
│   │   ├── corridor-3d-view.ts               # Three.js 3D corridor visualization
│   │   ├── dashboard-view.ts                 # Main Pomorskie AQI dashboard
│   │   ├── simulator-view.ts                 # Zero Trust S1–S7 & HitL simulator
│   │   └── worm-audit-view.ts                # WORM log explorer, filter & CSV export
│   ├── app.ts                                # Root component and workspace navigation
│   ├── app.html
│   ├── app.css
│   ├── app.config.ts
│   ├── app.config.server.ts
│   ├── app.routes.ts
│   ├── app.routes.server.ts
│   └── app.spec.ts
├── index.html
├── main.ts
├── main.server.ts
├── server.ts                                 # Express/SSR & server-side Gemini AI proxy
└── styles.css
public/
└── assets/aistudio/                          # Preview images
firestore.rules                               # Firestore security rules
firestore.rules.test.ts                       # Security rules tests
firebase-blueprint.json                       # Firestore collection schema blueprint
security_spec.md                              # Zero Trust security specification
```

The root component and `TelemetryStore` manage state-based workspace navigation across all views alongside `FirebaseSocStore` for authenticated SOC persistence. Views and chart modules are imported as standalone Angular components, while `server.ts` serves SSR pages and backend proxy endpoints (`/api/*`).

## Security & data-handling notes

The project explores telemetry security concepts including device/data verification, Ed25519 signatures (canonicalized per RFC 8785 in the target model), **Apache Kafka (KRaft) over mTLS** (with an optional edge-gateway MQTT over mTLS transport simulation in the UI), anomaly detection, and immutable/WORM-style SHA-256 audit history. Before using it with real devices or sensitive data:

- Treat the current application as a demonstrator until production integrations and controls are implemented and independently reviewed.
- Keep API keys and private signing material out of the repository, browser bundle, logs, and screenshots.
- Restrict Google Maps keys by API and application origin.
- Review server-side handling, authentication, authorization, transport security, key rotation, retention, and audit integrity for the actual deployment.
- Validate telemetry against trusted sources; a dashboard or simulation is not an authoritative measurement source.

## Contributing

Contributions are welcome. For substantial changes, open an issue first to discuss the proposed direction. Include relevant tests and run the applicable checks before submitting a pull request:

```bash
npm test
npm run lint
npm run build
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

<div align="center">

**A clearer view of air quality. A stronger model for trustworthy telemetry.**

</div>
