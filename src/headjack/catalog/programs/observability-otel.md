---
id: observability-otel
version: 1.0.0
title: Observability — OpenTelemetry
tags: [observability, otel, tracing, metrics]
license: MIT
inputs: {}
---

Instrument services with OpenTelemetry; export to an in-cluster collector.

- Use resource attributes (service.name, service.version, deployment.environment).
- Export OTLP over gRPC/HTTP securely; configure endpoints via env.
- Enable tracing and metrics; set sampling policies per env.
- Propagate `traceparent`; correlate logs with `trace_id`/`span_id`.
- Do not expose collectors publicly; gate OTLP/HTTP in dev by strict CORS if unavoidable.
