from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CityZone


BASE_RAINFALL_BY_ZONE = {
    "HYD-WARD-105": 8.0,
    "HYD-WARD-107": 10.0,
    "HYD-WARD-121": 12.0,
    "HYD-WARD-149": 6.0,
    "HYD-WARD-93": 10.0,
    "HYD-WARD-32": 14.0,
    "HYD-WARD-10": 11.0,
    "HYD-WARD-15": 8.0,
}

RAINFALL_PATTERN = (1.0, 1.25, 1.5, 1.25, 0.75, 0.25, 0.0)


async def get_rainfall_by_zone(
    db: AsyncSession,
    timestep_index: int,
) -> dict[str, float]:
    result = await db.execute(select(CityZone.code))
    zone_codes = list(result.scalars().all())

    if not zone_codes:
        raise ValueError("No city zones found")

    multiplier = RAINFALL_PATTERN[timestep_index % len(RAINFALL_PATTERN)]

    rainfall_by_zone = {}

    for zone_code in zone_codes:
        if zone_code not in BASE_RAINFALL_BY_ZONE:
            raise ValueError(f"No synthetic rainfall configuration for {zone_code}")

        rainfall_by_zone[zone_code] = round(
            BASE_RAINFALL_BY_ZONE[zone_code] * multiplier,
            2,
        )

    return rainfall_by_zone
