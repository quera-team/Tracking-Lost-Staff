# API Contracts

**Status:** Proposed version 1 contract. JSON is UTF-8; timestamps are ISO-8601 UTC. All protected routes require bearer access token. Use a common error envelope and do not expose database internals.

## Common schemas

`ErrorResponse = { error: { code: string, message: string, request_id: string, details?: object } }`.

`CaseSummary = { id: UUID, case_number: string, status: CaseStatus, priority: CasePriority, description: string, item: { category, color?, brand?, description? }, trip_id?: UUID, assigned_agent?: { id: UUID, display_name: string } | null, created_at: datetime, updated_at: datetime }`.

`Message = { id: UUID, client_message_id?: string, sender_type: PASSENGER|AGENT|AI|SYSTEM, sender?: { id, display_name } | null, body: string, created_at: datetime, delivery_state: PENDING|COMPLETED|FAILED }`. Passenger views exclude internal fields and agent-only delivery details.

`FoundItemSummary = { id, status, category, color?, brand?, description?, found_at, driver_report_count }`. Never return driver contact/private source details to passengers.

`Reservation = { id, found_item_id, case_id, status, reserved_at, expires_at?, cancelled_at?, cancellation_reason?, delivered_at? }` subject to caller visibility.

## Endpoint proposal

| Method and path | Request | Response | Auth and policy |
|---|---|---|---|
| `POST /api/v1/auth/login` | `{ email, password }` | `200 { access_token, token_type, expires_in, user }` | Public; `401` generic invalid credentials |
| `POST /api/v1/auth/refresh` | refresh credential per chosen scheme | `200 token response` | Authenticated refresh cookie/token; exact token scheme unresolved |
| `GET /api/v1/me` | — | `200 UserPublic` | Any authenticated user; no secrets |
| `GET /api/v1/trips` | query pagination | `200 { items: TripSummary[], next_cursor? }` | Passenger sees own trips; agents only through an authorized case workflow |
| `GET /api/v1/trips/{trip_id}` | — | `200 TripSummary` | Owner passenger; otherwise `404` (avoid existence leak) |
| `POST /api/v1/cases` | `{ trip_id?, description, item: { category, color?, brand?, description? }, initial_message: { client_message_id, body } }` | `201 CaseDetail` | Passenger; trip must belong to caller. Idempotency-Key required |
| `GET /api/v1/cases` | filters/cursor | `200 { items: CaseSummary[], next_cursor? }` | Passenger: own cases; agent: permitted queue/owned cases |
| `GET /api/v1/cases/{case_id}` | — | `200 CaseDetail` | Owner passenger or authorized agent; otherwise `404` |
| `POST /api/v1/cases/{case_id}/messages` | `{ client_message_id, body }` | `201 Message` or duplicate `200 Message` | Passenger owner or current owning agent; AI/system messages use internal command path |
| `GET /api/v1/cases/{case_id}/messages` | cursor/limit | `200 { items: Message[], next_cursor? }` | Passenger owner/current agent; stable chronological order |
| `GET /api/v1/cases/{case_id}/ai-stream` | optional turn key | SSE `event: token|completed|failed|cancelled` with `{ message_id?, text?, code? }` | Passenger owner or authorized agent. Persist request first; only completed assistant turn becomes completed message. Opening case does not stop stream; successful human assignment does |
| `POST /api/v1/cases/{case_id}/request-support` | `{}` + Idempotency-Key | `200 CaseSummary` | Passenger owner; idempotent status transition |
| `GET /api/v1/support/cases` | status/priority/cursor | `200 { items: CaseSummary[], next_cursor? }` | Support agent; queue excludes unauthorized private fields |
| `POST /api/v1/support/cases/{case_id}/claim` | `{}` + Idempotency-Key | `200 { case, assignment }` | Support agent; first atomic claim wins; already owned by other => `409` |
| `POST /api/v1/support/cases/{case_id}/transfer` | `{ target_agent_id, reason }` + Idempotency-Key | `200 { case, assignment }` | Current owner (or explicitly authorized supervisor if added); atomic |
| `PATCH /api/v1/support/cases/{case_id}` | `{ status?, priority? }` | `200 CaseSummary` | Current owner; valid transition only; event appended |
| `POST /api/v1/support/cases/{case_id}/notes` | `{ body }` | `201 InternalNote` | Current owner only; never passenger-readable or included in AI prompt |
| `POST /api/v1/support/driver-reports` | `{ tracking_code, reported_at, description, source_reference? }` | `201 DriverReport` | Support agent; duplicate tracking code => `409` or existing result when idempotency key matches |
| `POST /api/v1/support/found-items` | `{ category, color?, brand?, description?, storage_location?, found_at }` | `201 FoundItemSummary` | Support agent |
| `POST /api/v1/support/found-items/{item_id}/driver-reports:merge` | `{ report_ids: UUID[] }` + Idempotency-Key | `200 { item, reports }` | Support agent; link-only merge, all-or-nothing |
| `GET /api/v1/support/found-items` | filters/cursor | `200 { items: FoundItemSummary[], next_cursor? }` | Support agent |
| `POST /api/v1/support/cases/{case_id}/reservations` | `{ found_item_id, expires_at? }` + Idempotency-Key | `201 Reservation` | Current owner; unique active reservation enforced in DB |
| `POST /api/v1/support/reservations/{reservation_id}/cancel` | `{ reason }` + Idempotency-Key | `200 Reservation` | Current case owner; non-empty reason |
| `POST /api/v1/support/reservations/{reservation_id}/deliver` | `{ delivered_at? }` + Idempotency-Key | `200 { reservation, item, case, confirmation_message }` | Current owner; atomic delivery transaction |
| `GET /api/v1/cases/{case_id}/events` | cursor/limit | `200 { items: CaseEventPublic[], next_cursor? }` | Passenger gets public allow-listed events; agents get authorized operational events |

Endpoint names are proposals and can be adjusted before implementation. If agent release/reassignment uses a dedicated endpoint, it must have the same atomic ownership semantics as transfer.

## Idempotency contract

Require `Idempotency-Key` for case creation, support request, claim/transfer, merge, reservation, cancellation, and delivery. Require stable `client_message_id` per message. Key is scoped to actor and operation; same key + same normalized request returns original status/body; same key + different request returns `409 IDEMPOTENCY_KEY_REUSED`. Retention duration must be selected (proposal: at least 24 hours; longer for delivery and financial-like actions—delivery should retain a durable unique command reference).

## Error behavior

Use `400 VALIDATION_ERROR` for malformed data; `401 UNAUTHENTICATED`; `403 FORBIDDEN` only when resource existence is not sensitive; `404 NOT_FOUND` for inaccessible passenger-owned resources; `409 CASE_ALREADY_CLAIMED`, `ITEM_UNAVAILABLE`, `INVALID_STATE_TRANSITION`, `REPORT_ALREADY_LINKED`, or `IDEMPOTENCY_KEY_REUSED`; `422` only for syntactically valid but semantically invalid request if consistent with FastAPI conventions; `429 RATE_LIMITED`; `503 AI_UNAVAILABLE` (the original passenger message remains saved); `500 INTERNAL_ERROR` with request ID only. Validation errors must not echo secrets or private data. Conflict responses may include safe current state, not another passenger's identity.

## Authentication and authorization

Use short-lived bearer access tokens and a refresh strategy chosen before implementation. Validate role and active account on each request. Apply object-level authorization in service/query layer; never trust a client-supplied passenger ID or agent ID. Return `404` for cross-passenger object access. Agent access requires role plus current case ownership, except queue/claim operations. Internal notes have no passenger endpoint. SSE revalidates ownership at connection and checks assignment/status at safe boundaries; assignment changes cancel an agent/human-incompatible AI generation.
