# Local Database Setup

How to run the development PostgreSQL database, apply migrations, and load demo data. The schema itself is specified in [database-design.md](../architecture/database-design.md).

Requirements: Docker with Compose, and [uv](https://docs.astral.sh/uv/).

## First run

From the repository root:

1. Copy `.env.example` to `.env`. It holds development values only and is ignored by Git.
2. Start PostgreSQL and wait until it is healthy:

   ```sh
   docker compose up -d --wait
   ```

3. Create the tables and load the demo data:

   ```sh
   cd backend
   uv sync
   uv run alembic upgrade head
   uv run python -m app.seed
   ```

If port 5432 is unavailable (on Windows, Hyper-V may reserve it), choose another port such as `15432` in `.env`. Change it in both `POSTGRES_PORT` and `DATABASE_URL`.

## Demo data

| Username | Email | Role |
|---|---|---|
| `passenger1` | `passenger1@example.com` | Passenger |
| `passenger2` | `passenger2@example.com` | Passenger |
| `operator1` | `operator1@example.com` | Support agent |
| `operator2` | `operator2@example.com` | Support agent |

Every account uses the password `demo-password`.

The command also creates item categories, three vehicles, and four trips. The two passengers left the same car at 19:24 and 19:51 Tehran time, and each has one more trip in a different car. Running it again resets these rows without duplicating them. It refuses to run against a non-local database because the password is public.

**Password hashes:** `hash_password()` in `backend/app/seed.py` is a stand-in that uses scrypt from the Python standard library. When the authentication work (issue #31) adds the application's hash function, call that function there and run the seed again. Until the two match, the demo accounts cannot log in through the API.

## Everyday commands

Run these from `backend/`:

| Task | Command |
|---|---|
| Run the tests | `uv run pytest -q` |
| Apply new migrations | `uv run alembic upgrade head` |
| Show the current revision | `uv run alembic current` |
| Create a migration after changing a model | `uv run alembic revision --autogenerate -m "describe the change"` |

Review every generated migration before committing it. Alembic does not detect new sequences or changed `CHECK` constraints, so add those by hand.

Tests need the running database server. They create and drop their own temporary databases and do not touch the development data.

## Stop or reset

From the repository root, `docker compose down` stops the database and keeps its data.

`docker compose down -v` also **deletes all local data**. Afterwards, repeat steps 2 and 3.
