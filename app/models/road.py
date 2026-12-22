from datetime import datetime
from typing import Any

from geoalchemy2 import Geometry
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Road(Base):
    __tablename__ = "roads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    name: Mapped[str] = mapped_column(String(150), nullable=False)

    code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )

    start_zone_id: Mapped[int] = mapped_column(
        ForeignKey("city_zones.id"), nullable=False
    )

    end_zone_id: Mapped[int] = mapped_column(
        ForeignKey("city_zones.id"), nullable=False
    )

    road_type: Mapped[str] = mapped_column(String(50), nullable=False)

    is_operational: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )

    geometry: Mapped[Any] = mapped_column(
        Geometry(geometry_type="LINESTRING", srid=4326, spatial_index=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
