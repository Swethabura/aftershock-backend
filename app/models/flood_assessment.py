from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class FloodAssessment(Base):
    __tablename__ = "flood_assessments"

    __table_args__ = (
        UniqueConstraint(
            "simulation_id",
            "zone_id",
            "timestep_index",
            name="uq_flood_assessment_simulation_zone_timestep",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    simulation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("simulation_runs.id"),
        default=uuid4,
        nullable=False,
        index=True,
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("city_zones.id"),
        nullable=False,
        index=True,
    )

    rainfall_mm: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    duration_hours: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    flood_depth_mm: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    risk_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    assessed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    timestep_index: Mapped[int] = mapped_column(
        nullable=False,
    )
