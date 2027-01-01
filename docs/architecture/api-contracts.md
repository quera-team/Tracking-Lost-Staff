# API Contracts

**Status:** Consolidation baseline for version 1; decisions are governed by their status in [decision-register.md](decision-register.md) (§ Approval log), including the D-011 email-normalization baseline and D-022 vocabulary baseline which remain `PROPOSED`
**Authority:** This is the single API-contract document. JSON is UTF-8; timestamps are ISO-8601 UTC. All protected routes require a bearer access token.

## 1. Common conventions

- Base path: `/api/v1`.
- Use explicit request and response DTOs. Never serialize ORM entities directly.
- Use a common error envelope and do not expose database internals.
- Use opaque UUID identifiers. IDs are never authorization.
- Passenger-owned resources return `404` when inaccessible.
- Support owner-only operations require the support role and the current open case assignment.
- Contested mutations use optimistic concurrency. The transport is D-017; the baseline uses `expected_version` and accepts `If-Match` where supported. Stale writes return `409` or `412`.

### Error envelope

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "request_id": "string",
    "details": {}
  }
}
```

## 2. Common schemas

### User

```text
UserPublic = {
  id: UUID,
  email: string,
  display_name: string,
  role: PASSENGER | SUPPORT_AGENT,
  is_active: boolean
}
```

`email` is the canonical normalized authentication identifier proposed in D-011; the baseline has no `username` field. `role` values are the D-022 vocabulary baseline.

### Case

```text
CaseSummary = {
  id: UUID,
  case_number: string,
  status: AI_ACTIVE | WAITING_FOR_AGENT | IN_PROGRESS | CLOSED,
  priority: NORMAL | HIGH | URGENT,
  title: string,
  description: string,
  item: { category_id: UUID, category: string, attributes?: object },
  trip_id?: UUID,
  assigned_agent_id?: UUID | null,
  version: integer,
  created_at: datetime,
  updated_at: datetime
}

CaseDetail = CaseSummary & {
  lost_at?: datetime,
  lost_location?: string,
  requested_human_at?: datetime,
  closed_at?: datetime,
  closure_reason?: string,
  chat_version: integer
}
```

`trip_id` remains optional in the baseline pending D-001. Case lifecycle follows D-018: v1 prefers terminal `CLOSED` with no reopen, and an explicit transition table is required before implementation.

### Message

```text
Message = {
  id: UUID,
  client_message_id?: string,
  sender_type: PASSENGER | AGENT | AI | SYSTEM,
  sender?: { id: UUID, display_name: string } | null,
  body: string,
  delivery_state: PENDING | COMPLETED | FAILED | CANCELLED,
  completed_at?: datetime,
  created_at: datetime
}
```

Passenger views exclude internal fields and agent-only delivery details.

### CaseEvent

```text
CaseEventPublic = {
  id: UUID,
  case_id: UUID,
  actor_type: PASSENGER | AGENT | AI | SYSTEM,
  event_type: CASE_CREATED | ASSIGNED | TRANSFERRED | STATUS_CHANGED |
              RESERVATION_CREATED | RESERVATION_CANCELLED | DELIVERY_COMPLETED |
              MESSAGE_ADDED | DRIVER_REPORT_LINKED | CASE_CLOSED,
  occurred_at: datetime,
  metadata?: { schema_version: integer }  // see D22-02 baseline
}
```

`actor_type` identifies the event actor (audit concept) and is distinct from `message_sender_type` (message author). Both share current baseline values but are separate D-022 vocabularies; `AGENT` is valid here, `SUPPORT_AGENT` is a user role only.

`metadata` baseline (D-022, Option B, deferred event-specific schemas): optional; when present it is an allow-listed object containing only `schema_version` (integer, currently `1`) and no other keys. Producers must not emit undocumented keys; for `schema_version: 1` unknown keys are invalid. Event-specific keys are deferred and require a reviewed contract amendment defining key names, types, applicable event types, and privacy classification. `metadata` must never contain internal-note bodies, driver-private fields, credentials/tokens/passwords, raw prompt/model secrets, or unnecessary personal information. Agents receive the same allow-listed event schema; additional operational fields require an explicit contract change.

### InternalNote

```text
InternalNote = {
  id: UUID,
  case_id: UUID,
  author_agent_id: UUID,
  body: string,
  created_at: datetime,
  updated_at: datetime
}
```

Internal notes have support-only endpoints and never appear in passenger DTOs, public events, replay bodies, or AI context.

### FoundItem and DriverReport

```text
FoundItemPublic = {
  id: UUID,
  availability: AVAILABLE | RESERVED | DELIVERED | UNAVAILABLE,
  category_id: UUID,
  category: string,
  title: string,
  attributes?: object,
  found_at: datetime
}

FoundItemSupport = FoundItemPublic & {
  storage_location?: string,
  review_required: boolean,
  version: integer
}

DriverReport = {
  id: UUID,
  tracking_code: string,
  found_item_id?: UUID | null,
  description: string,
  reported_at: datetime,
  found_at?: datetime,
  found_location?: string,
  recorded_by_agent_id: UUID
}
```

`availability` is derived from reservations and item eligibility. Passenger responses never include driver-private fields, source references, or private markers. Support DTOs expose only the private fields required by the workflow.

### CaseItemMatch

```text
CaseItemMatch = {
  id: UUID,
  case_id: UUID,
  found_item_id: UUID,
  evaluated_by_agent_id: UUID,
  status: CANDIDATE | CONFIRMED | REJECTED,
  reason?: string,
  created_at: datetime,
  updated_at: datetime
}
```

### Reservation

```text
Reservation = {
  id: UUID,
  found_item_id: UUID,
  case_id: UUID,
  recipient_user_id: UUID,
  match_id?: UUID,
  status: ACTIVE | CANCELLED | DELIVERED,
  reserved_at: datetime,
  reserve_reason: string,
  cancelled_at?: datetime,
  cancellation_reason?: string,
  delivered_at?: datetime
}
```

`recipient_user_id` is always the case passenger. Automatic expiry is not part of the baseline; see D-005.

### Delivery receipt

```text
DeliveryReceipt = {
  delivery_operation_id: UUID,
  reservation_id: UUID,
  found_item_id: UUID,
  case_id: UUID,
  delivered_at: datetime,
  case_status: CLOSED,
  confirmation_message_id: UUID
}
```

The receipt is minimal. Receipt access after ownership changes is proposed in D-008 (not approved). Under D-007, delivery is a recorded physical handoff confirmed by the authorized agent; no signature or proof is collected in v1 unless the product requires it.

## 3. Endpoint proposal

| Method and path | Request | Response | Auth and policy |
|---|---|---|---|
| `POST /api/v1/auth/register` | `{ email, password, display_name }` | `201 UserPublic` | Public passenger self-registration. Always creates role `PASSENGER`; client-supplied role fields are rejected. Applies the D-011 canonical email rule; malformed input returns `400 VALIDATION_ERROR` without database details or another account's data. Duplicate canonical email returns generic `409 REGISTRATION_CONFLICT` without disclosing existing account data. Support agents are provisioned out of band, not through this endpoint. |
| `POST /api/v1/auth/login` | `{ email, password }` | `200 { access_token, token_type, expires_in, user }` | Public; email normalized per D-011. After login processing begins, malformed/unnormalizable email, unknown email, wrong password, and disabled account return the same generic `401` (no account-existence signal). Request-shape validation before credential authentication (e.g. malformed JSON/wrong field types) may return `400` but must not perform account lookup or disclose account state. Sets the rotating refresh cookie described below. |
| `POST /api/v1/auth/refresh` | Opaque random refresh credential from the `refresh_token` Secure, HttpOnly, SameSite=Strict cookie (`Path=/api/v1/auth`); no request body | `200 { access_token, token_type, expires_in, user }` with a rotated `refresh_token` cookie | Approved scheme per D-010: short-lived signed access JWT plus opaque random refresh token stored hashed server-side, rotated on use, with reuse detection and family revocation. Invalid, expired, revoked, replayed, or disabled-account credentials return the same generic `401 UNAUTHENTICATED` and clear the cookie. The cookie is sent only over HTTPS in secure deployments; cookie delivery remains conditional per D-010. |
| `POST /api/v1/auth/logout` | Refresh cookie (optional) | `204 No Content` | Idempotently revokes the refresh-token family when a valid presented token is found and clears the refresh cookie. No account state or token content is returned. |
| `GET /api/v1/me` | — | `200 UserPublic` | Any authenticated user; loads current active user/role from PostgreSQL on every request; no secrets. |
| `GET /api/v1/trips` | Pagination | `200 { items: TripSummary[], next_cursor? }` | Passenger sees own trips; agents only through an authorized case workflow. |
| `GET /api/v1/trips/{trip_id}` | — | `200 TripSummary` | Owner passenger; otherwise `404`. |
| `POST /api/v1/cases` | `{ trip_id?, title, description, category_id, item_attributes?, lost_at?, lost_location?, initial_message: { client_message_id, body } }` + `Idempotency-Key` | `201 CaseDetail` | Passenger; trip must belong to caller when supplied. |
| `GET /api/v1/cases` | Filters and cursor | `200 { items: CaseSummary[], next_cursor? }` | Passenger: own cases; agent: permitted queue or owned cases. |
| `GET /api/v1/cases/{case_id}` | — | `200 CaseDetail` | Owner passenger or authorized agent; otherwise `404`. |
| `POST /api/v1/cases/{case_id}/messages` | `{ client_message_id, body }` | `201 Message` or duplicate `200 Message` | Passenger owner or current owning agent; AI/system messages use the internal command path. |
| `GET /api/v1/cases/{case_id}/messages` | Cursor and limit | `200 { items: Message[], next_cursor? }` | Passenger owner or current agent; stable chronological order. |
| `GET /api/v1/cases/{case_id}/ai-stream` | Optional turn key | SSE `token`, `completed`, `failed`, or `cancelled` with `{ message_id?, text?, code? }` | Passenger owner or authorized agent; persist request first; only a completed assistant turn becomes a completed message. Under D-014, v1 SSE supports AI turns with persisted event or message IDs; durable delivery of all case updates is not promised. |
| `POST /api/v1/cases/{case_id}/request-support` | `{}` + `Idempotency-Key` | `200 CaseSummary` | Passenger owner; idempotent transition to `WAITING_FOR_AGENT`. |
| `GET /api/v1/support/cases` | Status, priority, cursor | `200 { items: CaseSummary[], next_cursor? }` | Support agent; queue excludes unauthorized private fields. |
| `POST /api/v1/support/cases/{case_id}/claim` | `{}` + `Idempotency-Key` | `200 { case, assignment }` | Support agent; first atomic claim wins; already owned by another returns `409 CASE_ALREADY_CLAIMED`. |
| `POST /api/v1/support/cases/{case_id}/transfer` | `{ target_agent_id, reason }` + `Idempotency-Key` | `200 { case, assignment }` | Current owner; atomic transfer; former owner loses access. |
| `PATCH /api/v1/support/cases/{case_id}` | `{ status?, priority?, expected_version }` | `200 CaseSummary` | Current owner; valid transition only; event appended; stale version returns `409` or `412`. |
| `GET /api/v1/support/cases/{case_id}/notes` | Cursor and limit | `200 { items: InternalNote[], next_cursor? }` | Current owner only; never passenger-readable or included in AI context. |
| `POST /api/v1/support/cases/{case_id}/notes` | `{ body }` + `Idempotency-Key` | `201 InternalNote` | Current owner only; never passenger-readable or included in AI context. |
| `POST /api/v1/support/driver-reports` | `{ tracking_code, reported_at, description, found_at?, found_location?, private_marker?, source_reference? }` + `Idempotency-Key` | `201 DriverReport` | Support agent; duplicate tracking code returns `409` or the existing result for the same idempotency key. |
| `POST /api/v1/support/found-items` | `{ category_id, title, attributes?, found_at, storage_location?, vehicle_id? }` + `Idempotency-Key` | `201 FoundItemSupport` | Support agent. |
| `POST /api/v1/support/found-items/{found_item_id}/driver-reports:merge` | `{ report_ids: UUID[] }` + `Idempotency-Key` | `200 { item, reports }` | Support agent; link-only merge; all-or-nothing; conflicting links return `409 REPORT_ALREADY_LINKED`. |
| `GET /api/v1/support/found-items` | Filters and cursor | `200 { items: FoundItemSupport[], next_cursor? }` | Support agent. |
| `POST /api/v1/support/cases/{case_id}/matches` | `{ found_item_id }` + `Idempotency-Key` | `201 CaseItemMatch` | Current case owner; creates a `CANDIDATE` match. |
| `PATCH /api/v1/support/case-item-matches/{match_id}` | `{ status: CONFIRMED \| REJECTED, reason?, expected_version? }` | `200 CaseItemMatch` | Current case owner; records the comparison decision. |
| `POST /api/v1/support/cases/{case_id}/reservations` | `{ found_item_id, match_id?, reserve_reason }` + `Idempotency-Key` | `201 Reservation` | Current owner; unique active reservation enforced in PostgreSQL. Under D-026, a confirmed `match_id` is required when the matching workflow is active; an explicit PM-approved product exception is the only path to reservation without a match. |
| `POST /api/v1/support/reservations/{reservation_id}/cancel` | `{ reason }` + `Idempotency-Key` | `200 Reservation` | Current case owner; non-empty reason; targets the specified reservation. |
| `POST /api/v1/support/reservations/{reservation_id}/deliver` | `{ delivered_at?, expected_version? }` + `Idempotency-Key` | `200 { reservation, item, case, confirmation_message, receipt }` | Current owner; atomic delivery transaction; receipt replay follows D-008. |
| `GET /api/v1/cases/{case_id}/events` | Cursor and limit | `200 { items: CaseEventPublic[], next_cursor? }` | Passenger gets public allow-listed events; agents get authorized operational events. |

Endpoint names remain proposals until implementation review. If a dedicated release or reassignment endpoint is added, it must use the same atomic ownership semantics as transfer.

## 4. Idempotency contract

Require `Idempotency-Key` for case creation, support request, claim/transfer, note creation, driver-report creation, found-item creation, report merge, match creation, reservation, cancellation, and delivery. Require a stable `client_message_id` per human message.

- Scope: authenticated actor + operation + key, stored in `idempotency_records`.
- Same key + same normalized request: return the original status and body after reauthorization.
- Same key + different request: return `409 IDEMPOTENCY_KEY_REUSED`.
- Store the idempotency row in the same transaction as the business operation.
- Retention duration remains open in D-016. Delivery must retain durable business-level duplicate protection beyond any short response-retention window.
- Never store internal notes or driver-private content in replay payloads.

## 5. Error behavior

- `400 VALIDATION_ERROR` for malformed data.
- `401 UNAUTHENTICATED` for missing or invalid credentials.
- `403 FORBIDDEN` only when resource existence is not sensitive.
- `404 NOT_FOUND` for inaccessible passenger-owned resources.
- `409 CASE_ALREADY_CLAIMED`, `ITEM_UNAVAILABLE`, `INVALID_STATE_TRANSITION`, `REPORT_ALREADY_LINKED`, `MATCH_ALREADY_EXISTS`, `IDEMPOTENCY_KEY_REUSED`, `REGISTRATION_CONFLICT`, or `STALE_RESOURCE`.
- `412 PRECONDITION_FAILED` when an `If-Match` precondition fails.
- `422` only for syntactically valid but semantically invalid requests when consistent with FastAPI conventions.
- `429 RATE_LIMITED`.
- `503 AI_UNAVAILABLE`; the original passenger message remains saved.
- `500 INTERNAL_ERROR` with a request ID only.

Validation errors must not echo secrets or private data. Conflict responses may include safe current state, never another passenger's identity.

## 6. Authentication and authorization

- Use short-lived signed bearer access tokens and the refresh scheme approved in D-010 (opaque random refresh token stored hashed server-side, rotated on use, with reuse detection and revocation; Secure, HttpOnly, SameSite cookie if deployment and browser model support it).
- Public registration creates passengers only. Support-agent accounts are provisioned out of band (for example with `python -m app.cli create-user`) and authenticate through the same login endpoint.
- Refresh-token families are stored in `refresh_sessions`; only SHA-256 digests of raw refresh tokens are persisted, and replaying a revoked token revokes the whole family.
- Login and refresh endpoints apply rate limits; rate-limit identifiers are hashed before storage in the limiter.
- Normalize `email` with the single deterministic rule proposed in D-011 on every create/update path, uniqueness check, and login lookup. The baseline exposes no `username` field or dual-identifier login endpoint.
- Validate signature, allowed algorithm, issuer, audience, expiry, not-before, and issued-at claims.
- Load the current user and verify the account is active; do not rely solely on a role embedded in a stale token.
- Apply object-level authorization in the service/query layer. Never trust a client-supplied passenger ID, agent ID, role, or ownership claim.
- Return `404` for cross-passenger object access where existence is sensitive.
- Agent access requires the support role plus current case ownership, except queue and claim operations.
- Internal notes have no passenger endpoint.
- SSE revalidates ownership at connection and checks assignment/status at safe boundaries. A successful human assignment cancels or stops an incompatible AI generation.
- Former owners lose restricted access immediately after transfer.
