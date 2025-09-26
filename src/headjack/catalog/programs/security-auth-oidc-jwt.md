---
id: security-auth-oidc-jwt
version: 1.0.0
title: Auth — OIDC + JWT Verification
tags: [security, auth, oidc, jwt]
license: MIT
inputs: {}
---

Authenticate with OIDC (PKCE) and verify JWTs precisely.

- Verify `iss`, `exp`, `nbf`, and `aud` claims; reject on mismatch.
- Fetch JWKS over HTTPS; cache and respect key rotation; handle kid changes.
- Allow small clock skew (e.g., ±60s) when validating time-based claims.
- Use audience-limited tokens; never forward browser tokens to internal services.
- Distinguish `401 Unauthorized` (no/invalid token) from `403 Forbidden` (valid token, insufficient scope/role).
