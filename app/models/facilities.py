from datetime import datetime
from typing import Any

from geoalchemy2 import Geometry
from sqlalchemy import (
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


class Hospital(Base):
    __tablename__ = "hospitals"

    __table_args__ = (
        CheckConstraint("total_beds >= 0", name="ck_hospitals_total_beds_nonnegative"),
        CheckConstraint(
            "available_beds >= 0 AND available_beds <= total_beds",
            name="ck_hospitals_available_beds_valid",
        ),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    name: Mapped[str] = mapped_column(String(150), nullable=False)

    code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )

    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    total_beds: Mapped[int] = mapped_column(Integer, nullable=False)

    available_beds: Mapped[int] = mapped_column(Integer, nullable=False)

    location: Mapped[Any] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("city_zones.id"), nullable=False, index=True
    )
