import asyncio
from uuid import uuid4

from sqlalchemy import select, func

from app.database.session import AsyncSessionLocal
from app.models.city import CityZone
from app.models.flood_assessment import FloodAssessment
from app.services.flood_simulation import persist_flood_timestep
from app.simulation.zone_parameters import ZONE_PARAMETERS


async def main():
    simulation_id = uuid4()

    rainfall_by_zone = {zone_code: 10.0 for zone_code in ZONE_PARAMETERS}

    previous_water_depths = {}

    async with AsyncSessionLocal() as db:
        result = await persist_flood_timestep(
            db=db,
            simulation_id=simulation_id,
            timestep_index=0,
            rainfall_by_zone=rainfall_by_zone,
            previous_water_depths=previous_water_depths,
            duration_hours=0.25,
        )

        print("Simulation ID:", simulation_id)
        print("Saved assessments:", len(result["assessments"]))

        query = await db.execute(
            select(
                CityZone.code,
                FloodAssessment.timestep_index,
                FloodAssessment.rainfall_mm,
                FloodAssessment.flood_depth_mm,
                FloodAssessment.risk_level,
            )
            .join(CityZone, FloodAssessment.zone_id == CityZone.id)
            .where(FloodAssessment.simulation_id == simulation_id)
            .order_by(CityZone.code)
        )

        for row in query.all():
            print(row)


if __name__ == "__main__":
    asyncio.run(main())
