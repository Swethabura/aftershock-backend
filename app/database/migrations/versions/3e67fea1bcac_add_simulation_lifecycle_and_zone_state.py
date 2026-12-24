
"""add simulation lifecycle and zone state

Revision ID: 3e67fea1bcac
Revises: fd1f8f269e0b
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "3e67fea1bcac"
down_revision: Union[str, Sequence[str], None] = "fd1f8f269e0b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # 1. Create simulation_runs
    op.create_table(
        "simulation_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("timestep_interval_minutes", sa.Integer(), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "completed_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # 2. Create simulation_zone_states
    op.create_table(
        "simulation_zone_states",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("simulation_id", sa.Uuid(), nullable=False),
        sa.Column("zone_id", sa.Integer(), nullable=False),
        sa.Column("current_water_depth_mm", sa.Float(), nullable=False),
        sa.Column("last_timestep_index", sa.Integer(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulation_runs.id"],
            name="fk_simulation_zone_states_simulation_id",
        ),
        sa.ForeignKeyConstraint(
            ["zone_id"],
            ["city_zones.id"],
            name="fk_simulation_zone_states_zone_id",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "simulation_id",
            "zone_id",
            name="uq_simulation_zone_state",
        ),
    )

    # 3. Create parent records for all existing simulations.
    # Preserve the existing assessment history.
    op.execute(
        sa.text("""
            INSERT INTO simulation_runs (
                id,
                status,
                timestep_interval_minutes,
                started_at,
                completed_at
            )
            SELECT
                simulation_id,
                'COMPLETED',
                15,
                MIN(assessed_at),
                MAX(assessed_at)
            FROM flood_assessments
            GROUP BY simulation_id
            ON CONFLICT (id) DO NOTHING
        """)
    )

    # 4. Add the named foreign key to existing assessments.
    op.create_foreign_key(
        "fk_flood_assessments_simulation_id",
        "flood_assessments",
        "simulation_runs",
        ["simulation_id"],
        ["id"],
    )


def downgrade() -> None:

    op.drop_constraint(
        "fk_flood_assessments_simulation_id",
        "flood_assessments",
        type_="foreignkey",
    )

    op.drop_table("simulation_zone_states")
    op.drop_table("simulation_runs")
