# API contract

Base path: `/api/v1`; JSON; ISO-8601 timestamps; amounts serialized as decimal strings to avoid binary floating-point loss; currency defaults to `ZAR`.

## Implemented

- `GET /health` → `200 {"status":"ok"}` (liveness only; no private data).

## Planned initial endpoints

- `POST /auth/register`, `POST /auth/login`, `GET /users/me` (Sprint 2).

Example transaction request: `{"amount":"125.50","currency":"ZAR","kind":"expense","category":"groceries","description":"Market","occurred_at":"2026-11-08T10:00:00+02:00"}`.

Errors use FastAPI validation format initially; the team should standardise an envelope `{ "error": { "code": "...", "message": "...", "details": [] } }` before broad client integration. Never leak stack traces or data owned by another user. Version incompatible API changes under a new version path.

## Local transaction endpoints

Development only, under `/api/v1`: POST and GET `/transactions`; GET, PUT, PATCH and DELETE `/transactions/{transaction_id}`. PUT replaces editable fields; PATCH changes submitted fields and rejects explicit nulls. List accepts `offset` (minimum 0) and `limit` (1�100, default 50), newest occurrence first. Missing records return 404; invalid input returns 422; delete returns 204 without a body.

Until authentication is implemented, requests share a dedicated fictional development user, created on first use. This is not authenticated ownership isolation. Requests outside `APP_ENV=development` return 503. Keep these routes local until authentication replaces this dependency.

API integration tests require the migrated local PostgreSQL database. They use an outer transaction rolled back after each test. If localhost connections hang on Windows, use 127.0.0.1 for the database host. Amounts are submitted and returned as decimal strings.

## Local income endpoints

Under `/api/v1/income`, POST creates an entry (201) and GET lists entries by received date and ID, newest first. GET and PATCH on `/{id}` read and edit one entry. DELETE on the same path returns 204. The list accepts `offset` (minimum 0) and `limit` (1–500, default 100).

Example request body: `{"source":"Demo tutoring","amount":"125.50","currency":"ZAR","received_on":"2026-12-01","notes":null}`. Currency defaults to ZAR. PATCH accepts individual fields, including null to clear notes. Missing records return 404 and invalid input returns 422. Income records are shared local demo data. All income routes return 503 outside development.