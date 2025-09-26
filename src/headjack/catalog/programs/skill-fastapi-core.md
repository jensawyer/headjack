---
id: skill-fastapi-core
version: 1.0.0
title: FastAPI Core Practices
tags: [python, api, fastapi]
license: MIT
inputs: {}
---

Build FastAPI services with clear, typed contracts and maintainable structure.

- Use Pydantic models for request/response; validate and coerce types strictly.
- Define routers per bounded context; keep path operations small and focused.
- Prefer dependency injection over globals; use `Depends` for services and auth.
- Return explicit `response_model` and status codes; avoid leaking internals.
- Centralize exception handling with `ExceptionHandler` and problem+json style.
- Support graceful startup/shutdown; manage resources via lifespan events.
- Use background tasks for non-critical side effects; avoid long requests.
- Keep OpenAPI accurate: use tags, summaries, examples; avoid fastapi magic.
- Pagination and filtering: stable patterns, validated query params, clear limits.
