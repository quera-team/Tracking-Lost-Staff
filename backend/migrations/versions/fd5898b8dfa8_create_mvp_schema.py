"""create mvp schema

Revision ID: fd5898b8dfa8
Revises:
Create Date: 2027-01-01 12:23:51.930759
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "fd5898b8dfa8"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # Autogenerate does not detect sequences, so this one is managed by hand.
    op.execute(sa.schema.CreateSequence(sa.Sequence("case_number_seq")))
    op.create_table(
        "item_categories",
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_item_categories")),
        sa.UniqueConstraint("code", name=op.f("uq_item_categories_code")),
    )
    op.create_table(
        "users",
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("username", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("role", sa.String(), nullable=False),
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "email = lower(btrim(email)) AND position('@' in email) > 1",
            name=op.f("ck_users_email_normalized"),
        ),
        sa.CheckConstraint(
            "role IN ('PASSENGER', 'SUPPORT_AGENT')", name=op.f("ck_users_role_valid")
        ),
        sa.CheckConstraint(
            "username ~ '^[a-z0-9][a-z0-9_.-]{2,31}$'",
            name=op.f("ck_users_username_format"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("email", name=op.f("uq_users_email")),
        sa.UniqueConstraint("username", name=op.f("uq_users_username")),
    )
    op.create_table(
        "vehicles",
        sa.Column("vehicle_identifier", sa.String(), nullable=True),
        sa.Column("make_model", sa.String(), nullable=True),
        sa.Column("color", sa.String(), nullable=True),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_vehicles")),
        sa.UniqueConstraint(
            "vehicle_identifier", name=op.f("uq_vehicles_vehicle_identifier")
        ),
    )
    op.create_table(
        "trips",
        sa.Column("passenger_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("origin", sa.String(), nullable=True),
        sa.Column("destination", sa.String(), nullable=True),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "ended_at IS NULL OR ended_at >= started_at",
            name=op.f("ck_trips_ended_after_started"),
        ),
        sa.ForeignKeyConstraint(
            ["passenger_id"],
            ["users.id"],
            name=op.f("fk_trips_passenger_id_users"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["vehicle_id"],
            ["vehicles.id"],
            name=op.f("fk_trips_vehicle_id_vehicles"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_trips")),
        sa.UniqueConstraint(
            "id", "passenger_id", name=op.f("uq_trips_id_passenger_id")
        ),
    )
    op.create_index(
        "ix_trips_passenger_id_started_at",
        "trips",
        ["passenger_id", sa.literal_column("started_at DESC")],
        unique=False,
    )
    op.create_table(
        "cases",
        sa.Column(
            "case_number",
            sa.String(),
            server_default=sa.text("'CASE-' || nextval('case_number_seq')"),
            nullable=False,
        ),
        sa.Column("passenger_id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=True),
        sa.Column("category_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column(
            "item_attributes",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("lost_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("lost_location", sa.String(), nullable=True),
        sa.Column("priority", sa.String(), server_default="NORMAL", nullable=False),
        sa.Column("status", sa.String(), server_default="AI_ACTIVE", nullable=False),
        sa.Column("assigned_agent_id", sa.Uuid(), nullable=True),
        sa.Column("requested_human_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closure_reason", sa.String(), nullable=True),
        sa.Column(
            "version", sa.BigInteger(), server_default=sa.text("1"), nullable=False
        ),
        sa.Column(
            "chat_version", sa.BigInteger(), server_default=sa.text("1"), nullable=False
        ),
        sa.Column(
            "summary_generation",
            sa.BigInteger(),
            server_default=sa.text("1"),
            nullable=False,
        ),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "(status = 'IN_PROGRESS') = (assigned_agent_id IS NOT NULL)",
            name=op.f("ck_cases_agent_only_in_progress"),
        ),
        sa.CheckConstraint(
            "jsonb_typeof(item_attributes) = 'object'",
            name=op.f("ck_cases_item_attributes_object"),
        ),
        sa.CheckConstraint(
            "priority IN ('NORMAL', 'HIGH', 'URGENT')",
            name=op.f("ck_cases_priority_valid"),
        ),
        sa.CheckConstraint(
            "status IN ('AI_ACTIVE', 'WAITING_FOR_AGENT', 'IN_PROGRESS', 'CLOSED')",
            name=op.f("ck_cases_status_valid"),
        ),
        sa.CheckConstraint(
            "version > 0 AND chat_version > 0 AND summary_generation > 0",
            name=op.f("ck_cases_versions_positive"),
        ),
        sa.ForeignKeyConstraint(
            ["assigned_agent_id"],
            ["users.id"],
            name=op.f("fk_cases_assigned_agent_id_users"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["item_categories.id"],
            name=op.f("fk_cases_category_id_item_categories"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["passenger_id"],
            ["users.id"],
            name=op.f("fk_cases_passenger_id_users"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["trip_id", "passenger_id"],
            ["trips.id", "trips.passenger_id"],
            name=op.f("fk_cases_trip_id_passenger_id_trips"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cases")),
        sa.UniqueConstraint("case_number", name=op.f("uq_cases_case_number")),
    )
    op.create_index(
        "ix_cases_assigned_agent_id_status",
        "cases",
        ["assigned_agent_id", "status"],
        unique=False,
    )
    op.create_index(
        "ix_cases_passenger_id_updated_at",
        "cases",
        ["passenger_id", sa.literal_column("updated_at DESC")],
        unique=False,
    )
    op.create_index(
        "ix_cases_status_priority_created_at",
        "cases",
        ["status", "priority", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_cases_status_priority_created_at", table_name="cases")
    op.drop_index("ix_cases_passenger_id_updated_at", table_name="cases")
    op.drop_index("ix_cases_assigned_agent_id_status", table_name="cases")
    op.drop_table("cases")
    op.drop_index("ix_trips_passenger_id_started_at", table_name="trips")
    op.drop_table("trips")
    op.drop_table("vehicles")
    op.drop_table("users")
    op.drop_table("item_categories")
    op.execute(sa.schema.DropSequence(sa.Sequence("case_number_seq")))
