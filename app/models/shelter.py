from datetime import datetime
from typing import Any

from geoalchemy2 import Geometry
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Shelter(Base):
    __tablename__ = "shelters"

    __table_args__ = (
        CheckConstraint(
            "total_capacity >= 0", name="ck_shelters_total_capacity_nonnegative"
        ),
        CheckConstraint(
            "occupied_capacity >= 0 AND occupied_capacity <= total_capacity",
            name="ck_shelters_occupied_capacity_valid",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    name: Mapped[str] = mapped_column(String(150), nullable=False)

    code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )

    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    total_capacity: Mapped[int] = mapped_column(Integer, nullable=False)

    occupied_capacity: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    is_operational: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )

    location: Mapped[Any] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    
    zone_id: Mapped[int] = mapped_column(
    ForeignKey("city_zones.id"),
    nullable=False,
    index=True
)
