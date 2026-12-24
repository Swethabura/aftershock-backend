
from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class SimulationZoneState(Base):
    __tablename__ = "simulation_zone_states"

    __table_args__ = (
        UniqueConstraint(
            "simulation_id",
            "zone_id",
            name="uq_simulation_zone_state",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    simulation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("simulation_runs.id"),
        nullable=False,
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("city_zones.id"),
        nullable=False,
    )

    current_water_depth_mm: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    last_timestep_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=-1,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
