import asyncio

from sqlalchemy import select, func

from app.database.session import AsyncSessionLocal
from app.models import CityZone, FloodIncident
from app.services.flood_simulation import persist_flood_timestep
from app.services.simulation_commands import create_simulation


async def test_incident_detection():
    async with AsyncSessionLocal() as db:
        # Create a fresh simulation
        simulation = await create_simulation(
            db=db,
            timestep_interval_minutes=15,
        )

        # Get all zone codes
        result = await db.execute(select(CityZone.code))
        zone_codes = list(result.scalars().all())

        # Artificially high rainfall to trigger incidents
        rainfall_by_zone = {code: 300.0 for code in zone_codes}

        await persist_flood_timestep(
            db=db,
            simulation_id=simulation.id,
            timestep_index=0,
            rainfall_by_zone=rainfall_by_zone,
            duration_hours=0.25,
        )

        # Count created incidents
        incident_result = await db.execute(
            select(func.count(FloodIncident.id)).where(
                FloodIncident.simulation_id == simulation.id
            )
        )

        incident_count = incident_result.scalar_one()

        print("Simulation ID:", simulation.id)
        print("Incidents created:", incident_count)

        incidents_result = await db.execute(
            select(FloodIncident).where(FloodIncident.simulation_id == simulation.id)
        )

        for incident in incidents_result.scalars().all():
            print(
                incident.zone_id,
                incident.severity,
                incident.status,
                incident.current_flood_depth_mm,
            )

        # Process another timestep with zero rainfall
        zero_rainfall = {code: 0.0 for code in zone_codes}

        await persist_flood_timestep(
            db=db,
            simulation_id=simulation.id,
            timestep_index=1,
            rainfall_by_zone=zero_rainfall,
            duration_hours=0.25,
        )

        # Retrieve updated incidents
        incidents_result = await db.execute(
            select(FloodIncident).where(FloodIncident.simulation_id == simulation.id)
        )

        print("\nAfter second timestep:")

        for incident in incidents_result.scalars().all():
            print(
                incident.zone_id,
                incident.severity,
                incident.status,
                incident.current_flood_depth_mm,
                incident.peak_flood_depth_mm,
            )

        # Process another timestep with zero rainfall
        await persist_flood_timestep(
            db=db,
            simulation_id=simulation.id,
            timestep_index=2,
            rainfall_by_zone=zero_rainfall,
            duration_hours=10,
        )

        print("\nAfter third timestep:")

        incidents_result = await db.execute(
            select(FloodIncident).where(FloodIncident.simulation_id == simulation.id)
        )

        for incident in incidents_result.scalars().all():
            print(
                incident.zone_id,
                incident.severity,
                incident.status,
                incident.current_flood_depth_mm,
                incident.peak_flood_depth_mm,
            )


if __name__ == "__main__":
    asyncio.run(test_incident_detection())
