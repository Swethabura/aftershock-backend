from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CityZone, FloodAssessment
from app.simulation.flood import simulate_flood_timestep


async def persist_flood_timestep(
    db: AsyncSession,
    simulation_id: UUID,
    timestep_index: int,
    rainfall_by_zone: dict[str, float],
    previous_water_depths: dict[str, float],
    duration_hours: float,
) -> dict:

    result = simulate_flood_timestep(
        rainfall_by_zone=rainfall_by_zone,
        duration_hours=duration_hours,
        previous_water_depths=previous_water_depths,
    )

    zone_result = await db.execute(select(CityZone.id, CityZone.code))

    zone_id_by_code = {code: zone_id for zone_id, code in zone_result.all()}

    records = []

    for assessment in result["assessments"]:
        zone_code = assessment["zone_code"]

        zone_id = zone_id_by_code.get(zone_code)

        if zone_id is None:
            raise ValueError(f"Zone not found: {zone_code}")

        records.append(
            FloodAssessment(
                simulation_id=simulation_id,
                zone_id=zone_id,
                timestep_index=timestep_index,
                rainfall_mm=assessment["rainfall_mm"],
                duration_hours=duration_hours,
                flood_depth_mm=assessment["flood_depth_mm"],
                risk_level=assessment["risk_level"],
            )
        )

    db.add_all(records)
    await db.commit()

    return result
