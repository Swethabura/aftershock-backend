
import asyncio

from app.database.session import AsyncSessionLocal
from app.services.flood_runner import run_flood_simulation


async def main():
    # Four 15-minute intervals.
    # Each value represents rainfall in millimetres.
    rainfall_schedule = [
        {
            "HYD-WARD-105": 10,
            "HYD-WARD-107": 12,
            "HYD-WARD-121": 15,
            "HYD-WARD-149": 8,
            "HYD-WARD-93": 14,
            "HYD-WARD-32": 18,
            "HYD-WARD-10": 11,
            "HYD-WARD-15": 9,
        },
        {
            "HYD-WARD-105": 15,
            "HYD-WARD-107": 18,
            "HYD-WARD-121": 20,
            "HYD-WARD-149": 12,
            "HYD-WARD-93": 19,
            "HYD-WARD-32": 24,
            "HYD-WARD-10": 16,
            "HYD-WARD-15": 13,
        },
        {
            "HYD-WARD-105": 20,
            "HYD-WARD-107": 22,
            "HYD-WARD-121": 25,
            "HYD-WARD-149": 17,
            "HYD-WARD-93": 23,
            "HYD-WARD-32": 28,
            "HYD-WARD-10": 21,
            "HYD-WARD-15": 18,
        },
        {
            "HYD-WARD-105": 5,
            "HYD-WARD-107": 8,
            "HYD-WARD-121": 10,
            "HYD-WARD-149": 6,
            "HYD-WARD-93": 9,
            "HYD-WARD-32": 12,
            "HYD-WARD-10": 7,
            "HYD-WARD-15": 5,
        },
    ]

    async with AsyncSessionLocal() as db:
        result = await run_flood_simulation(
            db=db,
            rainfall_schedule=rainfall_schedule,
            duration_hours=0.25,
        )

    print("\nSimulation completed")
    print("Simulation ID:", result["simulation_id"])
    print("Status:", result["status"])
    print("Timesteps:", result["total_timesteps"])
    print("Total assessments:", result["total_assessments"])

    print("\nFinal water depths:")
    for zone_code, depth in result["final_water_depths"].items():
        print(f"{zone_code}: {depth} mm")


if __name__ == "__main__":
    asyncio.run(main())
