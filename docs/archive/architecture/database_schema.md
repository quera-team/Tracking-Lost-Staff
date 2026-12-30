# Database Schema Documentation

**Database:** LOST + FOUND / PostgreSQL
**Total Tables:** 16

## Legend
- **PK** - Primary Key
- **FK** - Foreign Key
- **U** - Unique Constraint
- **U*** - Unique Constraint (with asterisk notation)
- **?** - Nullable field
- **arrows point to parent** - Relationship direction

## Tables

### case_events

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | bigint → cases |  |
|  | bigint → users |  |
|  | bigint → users |  |
|  | bigint, → reservations |  |
|  | bigint, → messages |  |
|  | action |  |
|  | reason? |  |
|  | occurred_at |  |

### cases

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | tracking_code |  |
|  | bigint → trips |  |
|  | bigint → categories |  |
|  | bigint → users |  |
|  | state |  |
|  | version |  |
|  | chat_version |  |
|  | timestamptz |  |
|  | timestamptz, |  |
|  | outcome? |  |
|  | close_reason? |  |

### categories

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
| PK | bigint |  |
| U | name |  |

### driver_reports

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | code |  |
|  | bigint → items |  |
|  | bigint → vehicles |  |
|  | bigint → categories |  |
|  | bigint → users |  |
|  | bigint → drivers |  |
|  | description |  |
|  | found_place |  |
|  | timestamptz |  |
|  | private_mark |  |
|  | reported_at |  |
|  | timestamptz |  |

### drivers

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | PK | bigint |
|  | full_name | text |
|  | mobile | text |
|  | is_active |  |
|  | timestamptz |  |
|  | * Unique for active drivers only |  |

### items

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | bigint → items |  |
|  | bigint → users |  |
|  | timestamptz, |  |
|  | version |  |

### messages

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | bigint → cases |  |
|  | bigint |  |
|  | bigint → users |  |
|  | kind |  |
|  | client_id? |  |
|  | body |  |
|  | timestamptz |  |

### model_runs

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | bigint → cases |  |
|  | bigint, → messages |  |
|  | bigint → messages |  |
|  | purpose |  |
|  | attempt |  |
|  | source_version |  |
|  | state |  |
|  | partial_text? |  |
|  | timestamptz, |  |
|  | first_chunk_at? |  |
|  | timestamptz, |  |
|  | input_tokens? |  |
|  | output_tokens? |  |
|  | error_code? |  |

### notes

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | bigint → cases |  |
|  | bigint → users |  |
|  | client_id |  |
|  | body |  |
|  | timestamptz |  |

### requests

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
| PK FK | bigint → users |  |
| PK | request_id |  |
|  | operation |  |
|  | payload_hash |  |
|  | result_ref? |  |
|  | timestamptz |  |

### reservations

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint |  |
|  | bigint → items |  |
|  | bigint → cases |  |
|  | bigint → users |  |
|  | reserved_at |  |
|  | reason |  |
|  | status |  |
|  | bigint → users |  |
|  | timestamptz, |  |
|  | cancel_reason? |  |

### sessions

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
| PK | uuid |  |
| FK | bigint → users |  |
|  | timestamptz |  |
|  | revoked_at? |  |

### summaries

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
|  | bigint → model_runs |  |
|  | generated_text? |  |
|  | edited_text? |  |
|  | decision |  |
|  | bigint → users |  |
|  | reviewed_at? |  |
|  | revision |  |

### trips

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
| PK | bigint |  |
| FK | bigint → users |  |
| FK | bigint → vehicles |  |
| FK | bigint → drivers |  |
|  | origin |  |
|  | destination |  |
|  | timestamptz |  |

### users

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
| PK | id | bigint |
| U | username | text |
|  | password_hash | text |
|  | display_name | text |
|  | role | text |
|  | enabled | boolean |

### vehicles

| Constraint | Column Name | Data Type |
|------------|-------------|-----------|
| PK | bigint |  |
| U | plate |  |
|  | model |  |
|  | color |  |

## Relationships

- sessions->users
- trips->users
- trips->vehicles
- trips->drivers
- driver_reports->users
- driver_reports->vehicles
- driver_reports->drivers
- driver_reports->categories
- driver_reports->items
- cases->users
- cases->trips
- cases->categories
- items->users
- items->items
- reservations->users
- reservations->cases
- reservations->items
- messages->users
- messages->cases
- notes->users
- notes->cases
- case_events->users
- case_events->cases
- case_events->reservations
- case_events->messages
- model_runs->cases
- model_runs->messages
- summaries->users
- summaries->model_runs
- requests->users
