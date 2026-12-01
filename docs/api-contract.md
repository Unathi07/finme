# API contract

Base path: `/api/v1`; JSON; ISO-8601 timestamps; amounts serialized as decimal strings to avoid binary floating-point loss; currency defaults to `ZAR`.

## Implemented

- `GET /health` â†’ `200 {"status":"ok"}` (liveness only; no private data).

## Planned initial endpoints

- `POST /auth/register`, `POST /auth/login`, `GET /users/me` (Sprint 2).
- `GET/POST /transactions`, `GET/PATCH/DELETE /transactions/{id}` (Sprint 1, protected before release).
- `GET/POST /income`, `GET/PATCH/DELETE /income/{id}` (Sprint 1, protected before release).

Example planned transaction request: `{"amount":"125.50","currency":"ZAR","kind":"expense","category":"groceries","description":"Market","occurred_at":"2026-11-08T10:00:00+02:00"}`.

Errors use FastAPI validation format initially; the team should standardise an envelope `{ "error": { "code": "...", "message": "...", "details": [] } }` before broad client integration. Never leak stack traces or data owned by another user. Version incompatible API changes under a new version path.

## Local transaction endpoints

Development only, under `/api/v1`: POST and GET `/transactions`; GET, PUT, PATCH and DELETE `/transactions/{transaction_id}`. PUT replaces editable fields; PATCH changes submitted fields and rejects explicit nulls. List accepts `offset` (minimum 0) and `limit` (1–100, default 50), newest occurrence first. Missing records return 404; invalid input returns 422; delete returns 204 without a body.

Until authentication is implemented, requests share a dedicated fictional development user, created on first use. This is not authenticated ownership isolation. Requests outside `APP_ENV=development` return 503. Keep these routes local until authentication replaces this dependency.

API integration tests require the migrated local PostgreSQL database. They use an outer transaction rolled back after each test. If localhost connections hang on Windows, use 127.0.0.1 for the database host. Amounts are submitted and returned as decimal strings.
