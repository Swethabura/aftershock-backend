from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class FloodIncident(Base):
    __tablename__ = "flood_incidents"

    __table_args__ = (
        UniqueConstraint(
            "simulation_id",
            "zone_id",
            name="uq_flood_incident_simulation_zone",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    simulation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("simulation_runs.id"),
        nullable=False,
        index=True,
    )

    zone_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("city_zones.id"),
        nullable=False,
        index=True,
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="ACTIVE",
    )

    current_flood_depth_mm: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    peak_flood_depth_mm: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    last_detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
