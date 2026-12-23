import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import AsyncSessionLocal
from app.services.flood_runner import run_flood_simulation
from app.simulation.zone_parameters import ZONE_PARAMETERS


async def main():
    rainfall_schedule = []

    for rainfall in [10, 15, 20, 5]:
        rainfall_schedule.append(
            {zone_code: float(rainfall) for zone_code in ZONE_PARAMETERS}
        )

    async with AsyncSessionLocal() as db:
        result = await run_flood_simulation(db=db, rainfall_schedule=rainfall_schedule)

    print("Simulation ID:", result["simulation_id"])
    print("Timesteps:", result["total_timesteps"])
    print("Total assessments:", result["total_assessments"])

    print("\nFinal water depths:")

    for zone_code, depth in result["final_water_depths"].items():
        print(zone_code, depth)


if __name__ == "__main__":
    asyncio.run(main())
